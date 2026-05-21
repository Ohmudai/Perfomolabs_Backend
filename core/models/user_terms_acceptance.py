from django.db import models
from core.models.terms_and_conditions import TermsAndCondition
from core.models.user.users import User
from core.models.company import Company

class UserTermsAcceptance(models.Model):
    id = models.AutoField(primary_key=True)

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="terms_acceptances"
    )

    terms = models.ForeignKey(
        TermsAndCondition,
        on_delete=models.CASCADE,
        related_name="accepted_users"
    )

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="terms_acceptances",
        blank=True,
        null=True,
    )

    version = models.CharField(max_length=20)

    accepted_at = models.DateTimeField(auto_now_add=True)


    class Meta:
        db_table = "user_terms_acceptance"
        unique_together = ("user", "terms")
        ordering = ["-accepted_at"]

    def __str__(self):
        return f"{self.user} accepted {self.terms} (v{self.version})"