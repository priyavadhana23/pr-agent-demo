def add(a,b):
    return a+b


def subtract(a,b):
    return a-b


def divide(a,b):
    print("Dividing numbers")
    return a/b


def login(username,password):
    if username=="admin" and password=="123456":
        return True
    return False