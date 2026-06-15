def get_company_modules(company_subscription):
        if company_subscription.modules_access.exists():
            return company_subscription.modules_access.all()

        return company_subscription.subscription_plan.modules_access.all()