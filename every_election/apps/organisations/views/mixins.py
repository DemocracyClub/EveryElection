from core.helpers import parse_date_or_404
from django.conf import settings
from django.http import Http404
from organisations.models import Organisation, OrganisationDivisionSet


class DivisionSetLookupMixin:
    """
    Finds a division set from the URL kwargs `organisation_type`,
    `official_identifier`, `date` and `divset_date`. Works in Django and
    DRF views.

    Neither date has to be a start date: `date` matches the organisation
    that existed on that date, and `divset_date` matches that
    organisation's division set that was active on that date.

    Provisional organisations are only found when
    SHOW_PROVISIONAL_ORGANISATIONS is True.
    """

    def get_organisation_queryset(self):
        if settings.SHOW_PROVISIONAL_ORGANISATIONS:
            return Organisation.private_objects.all()
        return Organisation.public_objects.all()

    def get_organisation(self) -> Organisation:
        try:
            return self.get_organisation_queryset().get_by_date(
                organisation_type=self.kwargs["organisation_type"],
                official_identifier=self.kwargs["official_identifier"],
                date=parse_date_or_404(self.kwargs["date"]),
            )
        except Organisation.DoesNotExist:
            raise Http404()

    def get_divisionset_queryset(self, organisation: Organisation):
        """
        The division sets of `organisation` that get_divisionset()
        chooses from. Override to annotate them.
        """
        # The related manager sets each division set's `organisation`
        # to this instance, so building its URL doesn't fetch it again.
        return organisation.divisionset.all()

    def get_divisionset(self) -> OrganisationDivisionSet:
        organisation = self.get_organisation()
        try:
            return (
                self.get_divisionset_queryset(organisation)
                .filter_by_date(parse_date_or_404(self.kwargs["divset_date"]))
                .get()
            )
        except OrganisationDivisionSet.DoesNotExist:
            raise Http404()
