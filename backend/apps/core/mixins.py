class OwnedQuerySetMixin:
    """Scopes a ModelViewSet's queryset and creation to request.user.

    Every app with per-user data (vehicles, trips, fuel logs, ...) mixes
    this in instead of repeating `.filter(owner=request.user)` in each
    view — see section 70 of the architecture plan (strict isolation
    between users' data).
    """

    owner_field = "owner"

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(**{self.owner_field: self.request.user})

    def perform_create(self, serializer):
        serializer.save(**{self.owner_field: self.request.user})
