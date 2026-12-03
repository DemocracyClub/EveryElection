import re

from django.db import migrations
from django.db.models import F


def territory_code(review):
    return review.organisation.territory_code if review.organisation else None


def year_from_title(review):
    # Titles end in the year, e.g. "The Flintshire (Communities) Order 2016".
    # Returns infinity if there isn't one so that year comparisons don't match.
    match = re.search(r"\b(\d{4})\b", review.legislation_title)
    return int(match.group(1)) if match else float("inf")


def seed_review_body_field(apps, schema_editor):
    OrganisationBoundaryReview = apps.get_model(
        "organisations", "OrganisationBoundaryReview"
    )
    BoundaryReviewBody = apps.get_model("organisations", "BoundaryReviewBody")
    db_alias = schema_editor.connection.alias

    # Assign existing reviews to the correct ReviewBody
    # using data that exists in the DB
    # Rules are checked in order, the first matching rule wins
    rules = [
        (
            lambda r: (
                r.legislation_title
                == "The Parliamentary Constituencies Order 2023"
                and r.slug == "nia"
            ),
            "BCNI",
        ),
        (
            lambda r: r.consultation_url.startswith("https://boundaries.scot"),
            "Boundaries Scotland",
        ),
        (
            lambda r: r.consultation_url.startswith(
                "https://www.dbcc.gov.wales"
            ),
            "DBCC",
        ),
        (
            lambda r: r.consultation_url.startswith(
                "https://senedd.assembly.wales"
            ),
            "LDBCW",
        ),
        (
            lambda r: r.consultation_url.startswith("https://ldbc.gov.wales"),
            "LDBCW",
        ),
        (
            lambda r: (
                r.legislation_title
                == "The District Electoral Areas (Northern Ireland) Order 2014"
            ),
            "LGBCNI",
        ),
        (
            lambda r: r.consultation_url.startswith(
                "http://www.lgbc-scotland.gov.uk"
            ),
            "LGBCS",
        ),
        (
            lambda r: r.consultation_url.startswith("http://ldbc.gov.wales"),
            "LDBCW",
        ),
        (
            lambda r: territory_code(r) == "WLS" and year_from_title(r) <= 2023,
            "LDBCW",
        ),
        (
            lambda r: territory_code(r) == "SCT" and year_from_title(r) <= 2020,
            "LGBCS",
        ),
    ]
    default_short_name = "LGBCE"

    short_names = {short_name for _, short_name in rules} | {default_short_name}
    bodies = {
        short_name: BoundaryReviewBody.objects.using(db_alias).get(
            short_name=short_name
        )
        for short_name in short_names
    }

    for review in (
        OrganisationBoundaryReview.objects.using(db_alias)
        .filter(review_body__isnull=True)
        .select_related("organisation")
    ):
        short_name = next(
            (name for matches, name in rules if matches(review)),
            default_short_name,
        )
        review.review_body = bodies[short_name]
        review.save(update_fields=["review_body"], using=db_alias)

    # consistency check
    # if we messed up, this will roll back the migration
    mismatched = (
        OrganisationBoundaryReview.objects.using(db_alias)
        .filter(organisation__isnull=False, review_body__isnull=False)
        .exclude(organisation__territory_code=F("review_body__territory_code"))
        .select_related("organisation", "review_body")
    )
    if mismatched.exists():
        details = ", ".join(
            f"{r.slug} ({r.organisation.territory_code} vs "
            f"{r.review_body.short_name} {r.review_body.territory_code})"
            for r in mismatched
        )
        raise ValueError(
            f"Review body territory doesn't match organisation territory: {details}"
        )


def clear_review_body_field(apps, schema_editor):
    OrganisationBoundaryReview = apps.get_model(
        "organisations", "OrganisationBoundaryReview"
    )
    db_alias = schema_editor.connection.alias
    OrganisationBoundaryReview.objects.using(db_alias).update(review_body=None)


class Migration(migrations.Migration):
    dependencies = [
        ("organisations", "0086_organisationboundaryreview_review_body"),
    ]

    operations = [
        migrations.RunPython(seed_review_body_field, clear_review_body_field),
    ]
