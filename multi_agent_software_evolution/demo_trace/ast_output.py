class UserManager:

    def validate_user(self,user):

        if user != None:

            if user.active == True:

                return True

        return False


class PaymentProcessor:

    def process_payment(self,amount):

        if amount > 0:

            return True

        return False


class Logger:

    def should_log(self,enabled):

        if enabled == True:

            return True

        return False