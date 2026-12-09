from django.db import migrations

init_data = [
    {
        "full_name": "The Local Government Boundary Commission for England",
        "short_name": "LGBCE",
        "url": "https://www.lgbce.org.uk/",
        "territory_code": "ENG",
        "start_date": None,
        "end_date": None,
        "notes": "LGBCE handles boundary reviews for Local councils and GLA in England",
    },
    {
        "full_name": "Local Democracy and Boundary Commission for Wales",
        "short_name": "LDBCW",
        "url": "",
        "territory_code": "WLS",
        "start_date": None,
        "end_date": "2024-06-30",
        "notes": "LDBCW used to handle Local and Senedd reviews in Wales. It was replaced by DBCC in 2024",
    },
    {
        "full_name": "Democracy and Boundary Commission Cymru",
        "short_name": "DBCC",
        "url": "https://www.dbcc.gov.wales/",
        "territory_code": "WLS",
        "start_date": "2024-07-01",
        "end_date": None,
        "notes": "DBCC handles boundary reviews for Local councils and Senedd in Wales",
    },
    {
        "full_name": "Local Government Boundary Commission for Scotland",
        "short_name": "LGBCS",
        "url": "",
        "territory_code": "SCT",
        "start_date": None,
        "end_date": "2021-05-13",
        "notes": "Local Government Boundary Commission for Scotland used to handle boundary reviews for Local councils in Scotland and Scottish Parliament. It was replace by Boundaries Scotland in 2021.",
    },
    {
        "full_name": "Boundaries Scotland",
        "short_name": "Boundaries Scotland",
        "url": "https://www.boundaries.scot/",
        "territory_code": "SCT",
        "start_date": "2021-05-14",
        "end_date": None,
        "notes": "Boundaries Scotland handles boundary reviews for Local councils in Scotland and Scottish Parliament",
    },
    {
        "full_name": "Local Government Boundaries Commissioner for Northern Ireland",
        "short_name": "LGBCNI",
        "url": "https://www.lgbc-ni.org.uk/",
        "territory_code": "NIR",
        "start_date": None,
        "end_date": None,
        "notes": "LGBCNI handles boundary reviews for Local councils in Northern Ireland",
    },
    {
        "full_name": "Boundary Commission for England",
        "short_name": "BCE",
        "url": "https://boundarycommissionforengland.independent.gov.uk/",
        "territory_code": "ENG",
        "start_date": None,
        "end_date": None,
        "notes": "BCE reviews UK Parliament constituencies in England",
    },
    {
        "full_name": "Boundary Commission for Wales",
        "short_name": "BCW",
        "url": "https://www.bcomm-wales.gov.uk/",
        "territory_code": "WLS",
        "start_date": None,
        "end_date": None,
        "notes": "BCW reviews UK Parliament constituencies in Wales",
    },
    {
        "full_name": "Boundary Commission for Scotland",
        "short_name": "BCS",
        "url": "https://www.bcomm-scotland.independent.gov.uk/",
        "territory_code": "SCT",
        "start_date": None,
        "end_date": None,
        "notes": "BCS reviews UK Parliament constituencies in Scotland",
    },
    {
        "full_name": "Boundary Commission for Northern Ireland",
        "short_name": "BCNI",
        "url": "https://www.boundarycommission.org.uk/",
        "territory_code": "NIR",
        "start_date": None,
        "end_date": None,
        "notes": "BCNI reviews UK Parliament constituencies in Northern Ireland",
    },
    {
        "full_name": "Self review (England)",
        "short_name": "SELF-ENG",
        "url": "",
        "territory_code": "ENG",
        "start_date": None,
        "end_date": None,
        "notes": "Community Governance Review conducted by the council under the Local Government and Public Involvement in Health Act 2007",
    },
    {
        "full_name": "Self review (Wales)",
        "short_name": "SELF-WLS",
        "url": "",
        "territory_code": "WLS",
        "start_date": None,
        "end_date": None,
        "notes": "Community Review conducted by the council under Local Government (Democracy) (Wales) Act 2013",
    },
]


def seed_boundary_review_bodies(apps, schema_editor):
    BoundaryReviewBody = apps.get_model("organisations", "BoundaryReviewBody")
    BoundaryReviewBody.objects.using(
        schema_editor.connection.alias
    ).bulk_create([BoundaryReviewBody(**row) for row in init_data])


def clear_boundary_review_bodies(apps, schema_editor):
    BoundaryReviewBody = apps.get_model("organisations", "BoundaryReviewBody")
    BoundaryReviewBody.objects.using(
        schema_editor.connection.alias
    ).all().delete()


class Migration(migrations.Migration):
    dependencies = [
        ("organisations", "0083_boundaryreviewbody"),
    ]

    operations = [
        migrations.RunPython(
            seed_boundary_review_bodies, clear_boundary_review_bodies
        ),
    ]
