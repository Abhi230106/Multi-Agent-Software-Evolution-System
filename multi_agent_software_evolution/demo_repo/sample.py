class UserManager:

    def validate(self,user):

        if user!=None:

            if user.active==True:

                return True

        return False


class PaymentProcessor:

    def process(self,amount):

        if amount>0:

            return True

        return False
