class UserManager:
    def validate_user(self, user):
        return user is not None and user.active


class PaymentProcessor:
    def process_payment(self, amount):
        return amount > 0


class Logger:
    def should_log(self, enabled):
        return enabled