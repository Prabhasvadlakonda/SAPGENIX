try:
    a=int(input("enter a number:"))
    b=int(input("enter a number:"))
    c=a/b
    print(c)
except ZeroDivisionError as e:
    print("if denominatior is zero it is ",e)

except ValueError as e:
    print("Invalid input. Please enter a valid number.")
    
