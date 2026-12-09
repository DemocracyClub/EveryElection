import re

from django.contrib.gis.db import models
from django.core.exceptions import ValidationError
from django.db.models import Q
from django_extensions.db.models import TimeStampedModel
from elections.baker import send_event

from .divisions import OrganisationDivisionSet, TerritoryCode
from .organisations import OrganisationChange


class OrganisationBoundaryReviewQuerySet(models.QuerySet):
    def unprocessed(self):
        """
        Indicates that the OrganisationBoundaryReview has not been processed yet
        """
        return self.exclude(
            Q(organisation__isnull=True)
            | Q(boundaries_url__exact="")
            | Q(legislation_url__exact="")
            | Q(consultation_url__exact="")
            | Q(legislation_title__exact="")
        ).filter(divisionset=None)

    def needs_end_date(self):
        """
        Filters where status is complete, but we need to enter an end date before it's ready for processing
        """
        return self.unprocessed().filter(effective_date=None)

    def has_corrections_issued(self):
        return self.filter(correction_slips__isnull=False)


class ReviewStatus(models.TextChoices):
    COMPLETED = "COMPLETED", "Completed"
    CURRENT = "CURRENT", "Currently in Review"


class EditStatus(models.TextChoices):
    UNLOCKED = "UNLOCKED", "Unlocked"
    LOCKED = "LOCKED", "Locked"


class PublicVisibility(models.TextChoices):
    HIDDEN = "HIDDEN", "Hidden"
    CONSULTATION = "CONSULTATION", "Consultation"
    MAP = "MAP", "Map"


class OrganisationBoundaryReview(TimeStampedModel):
    organisation = models.ForeignKey(
        "Organisation", null=True, blank=True, on_delete=models.CASCADE
    )
    divisionset = models.OneToOneField(
        OrganisationDivisionSet, null=True, blank=True, on_delete=models.CASCADE
    )
    review_body = models.ForeignKey(
        "BoundaryReviewBody", on_delete=models.CASCADE
    )
    legislation_title = models.CharField(blank=True, default="")
    slug = models.CharField()
    consultation_url = models.URLField(blank=True, default="")
    boundaries_url = models.CharField(blank=True, default="")
    status = models.CharField(choices=ReviewStatus.choices)
    public_visibility = models.CharField(
        choices=PublicVisibility.choices,
        default=PublicVisibility.HIDDEN,
        help_text=(
            "Hidden: does not appear in API or on WCIVF<br>"
            "Consultation: appears in API and WCIVF links to consultation<br>"
            "Map: appears in API and WCIVF shows maps with boundaries"
        ),
    )
    latest_event = models.CharField(blank=True, default="")
    legislation_url = models.URLField(blank=True, default="")
    legislation_made = models.BooleanField(default=False)
    effective_date = models.DateField(blank=True, null=True, default=None)
    edit_status = models.CharField(
        choices=EditStatus.choices, default=EditStatus.UNLOCKED
    )

    objects = OrganisationBoundaryReviewQuerySet.as_manager()

    def __str__(self):
        return self.title

    @property
    def title(self):
        title = f"{self.review_body.short_name} review for {self.organisation.common_name}"
        if self.effective_date:
            title += f" {self.effective_date:%Y}"
        return title + f" ({self.status})"

    @property
    def s3_directory_key(self):
        if self.legislation_title:
            return f"{self.slug}/{self.legislation_title}"
        return None

    @property
    def s3_boundaries_key(self):
        if (file_name := self.boundary_file_name) and self.s3_directory_key:
            return f"{self.s3_directory_key}/{file_name}"
        return None

    @property
    def s3_eco_key(self):
        return f"{self.s3_directory_key}/eco.csv"

    @property
    def s3_end_date_key(self):
        return f"{self.s3_directory_key}/end_date.csv"

    @property
    def boundary_file_name(self):
        try:
            return self.boundaries_url.split("/")[-1]
        except AttributeError:
            return None

    @property
    def lgbce_boundary_url(self):
        return f"https://www.lgbce.org.uk{self.boundaries_url}"

    @property
    def cleaned_legislation_url(self):
        url = self.legislation_url.replace("/id/", "/")
        url = re.search(
            r"www.legislation.gov.uk/(wsi|uksi|ssi)/\d+/\d+",
            url,
        ).group()
        return f"https://{url}"

    @property
    def generic_title(self):
        if self.legislation_title:
            return self.legislation_title
        return f"Boundary review for {self.organisation.common_name} ({self.status})"

    @property
    def can_upload_boundaries(self):
        return bool(self.boundaries_url)

    @property
    def can_make_end_date_csv(self):
        return bool(
            self.effective_date and self.organisation and not self.divisionset
        )

    @property
    def can_make_eco_csv(self):
        return bool(
            self.consultation_url
            and self.cleaned_legislation_url
            and self.legislation_title
            and self.organisation
            and not self.divisionset
        )

    @property
    def can_write_csv_to_s3(self):
        return bool(
            self.can_make_eco_csv
            and self.can_make_end_date_csv
            and not self.divisionset
        )

    def clean(self):
        if (
            self.public_visibility == PublicVisibility.CONSULTATION
            and not self.consultation_url
        ):
            raise ValidationError(
                {
                    "public_visibility": "Consultation visibility requires a consultation URL"
                }
            )

        if (
            self.public_visibility == PublicVisibility.MAP
            and not self.divisionset
        ):
            raise ValidationError(
                {"public_visibility": "Map visibility requires a divisionset"}
            )

    def save(self, push_event=True, *args, **kwargs):
        super().save(*args, **kwargs)
        if push_event:
            send_event(
                detail={"description": "boundary review saved"},
                detail_type="boundary_change_set_changed",
            )


class OrganisationBoundaryReviewCorrectionSlip(TimeStampedModel):
    """
    LGBCE sometimes publishes corrections slips for review legislation on their site.
    This Model lets us track correction slips for a boundary review.
    """

    boundary_review = models.ForeignKey(
        OrganisationBoundaryReview,
        blank=True,
        on_delete=models.CASCADE,
        related_name="correction_slips",
    )
    title = models.CharField(max_length=255)
    url = models.URLField()

    def __str__(self):
        return f"{self.title}"

    class Meta:
        verbose_name = "Correction Slip"
        verbose_name_plural = "Correction Slips"
        constraints = [
            models.UniqueConstraint(
                fields=["boundary_review", "url"],
                name="unique_correction_slip",
            )
        ]


class OCLPublicVisibility(models.TextChoices):
    HIDDEN = "HIDDEN", "Hidden"
    INFORM = "INFORM", "Inform"
    MAP = "MAP", "Map"


class OrganisationChangeLegislation(TimeStampedModel):
    """
    A model for legislation that can:

    - Create or end organisations
    - Modify organisation boundaries

    Some examples include:

    - The Surrey (Structural Changes) Order 2026: https://www.legislation.gov.uk/uksi/2026/264/made
    - The Glasgow and North Lanarkshire Boundaries Amendment Order 2018: https://www.legislation.gov.uk/ssi/2018/308/made
    - The Hampshire and the Solent Combined County Authority Regulations 2026: https://www.legislation.gov.uk/uksi/2026/595

    """

    provisional_name = models.CharField(blank=True, default="", max_length=255)
    affected_organisations = models.ManyToManyField(
        "Organisation",
        through=OrganisationChange,
        blank=True,
    )
    public_visibility = models.CharField(
        choices=OCLPublicVisibility.choices, default=OCLPublicVisibility.HIDDEN
    )
    information_url = models.URLField(
        blank=True,
        default="",
        help_text="A Link to a general, multi-org information resource",
    )
    explanation = models.TextField(blank=True, default="")
    legislation_title = models.CharField(blank=True, default="")
    legislation_url = models.URLField(blank=True, default="")
    legislation_made = models.BooleanField(default=False)
    effective_date = models.DateField(blank=True, null=True, default=None)

    class Meta(TimeStampedModel.Meta):
        verbose_name_plural = "Organisation Change Legislation"
        constraints = [
            models.CheckConstraint(
                condition=Q(provisional_name__gt="")
                | Q(legislation_title__gt=""),
                name="provisional_name_or_legislation_title_not_blank",
            )
        ]

    def __str__(self):
        return self.generic_title

    @property
    def generic_title(self):
        if self.legislation_title:
            return self.legislation_title
        return self.provisional_name


class BoundaryReviewBody(models.Model):
    """
    An organisation that conducts boundary reviews
    e.g: LGBCE, DBCC, etc
    """

    full_name = models.CharField(max_length=200, blank=False)
    short_name = models.CharField(max_length=50, blank=False, unique=True)
    url = models.URLField(blank=False)
    territory_code = models.CharField(
        blank=False,
        max_length=10,
        choices=TerritoryCode.choices,
        verbose_name="Territory",
    )
    start_date = models.DateField(blank=True, null=True, default=None)
    end_date = models.DateField(blank=True, null=True, default=None)
    notes = models.TextField(blank=True, default="")

    class Meta:
        verbose_name_plural = "Boundary Review Bodies"

    def __str__(self):
        return self.full_name
