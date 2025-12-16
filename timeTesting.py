import time

rounds = 10000000
outcome = "yes"

start = time.time() #What I would do by default
for _ in range(rounds):
    if(outcome.lower() != "yes" and outcome.lower() != "no" and outcome.lower() != "maybe"):
        print("Outcome not correct")
end = time.time()
print("or statement took ", (end-start), "seconds")

start = time.time() #Lowering only once
outcome2 = outcome.lower()
for _ in range(rounds):
    if(outcome2 != "yes" and outcome2 != "no" and outcome2 != "maybe"):
        print("Outcome not correct")
end = time.time()
print("or statement2 took", (end-start), "seconds")

start = time.time() #No short circuiting
for _ in range(rounds):
    if(outcome.lower() != "no" and outcome.lower() != "maybe" and outcome.lower() != "yes"):
        print("Outcome not correct")
end = time.time()
print("or statement3 took", (end-start), "seconds")

start = time.time() #Checking a list
for _ in range(rounds):
    if(outcome.lower() not in ["yes", "no", "maybe"]):
        print("Outcome not correct")
end = time.time()
print("list lookup1 took ", (end-start), "seconds")

start = time.time() #Only defining a list once
mylist = ["yes", "no", "maybe"]
for _ in range(rounds):
    if(outcome.lower() not in mylist):
        print("Outcome not correct")
end = time.time()
print("list lookup2 took ", (end-start), "seconds")

start = time.time() #set Lookup
myset = {"yes", "no", "maybe"}
for _ in range(rounds):
    if(outcome.lower() not in myset):
        print("Outcome not correct")
end = time.time()
print("set lookup took   ", (end-start), "seconds")


start = time.time() #set Lookup
for _ in range(rounds):
    if(outcome.lower() != "yes" and outcome.lower != "no"):
        print("Outcome not correct")
end = time.time()
print("final1 took   ", (end-start), "seconds")

start = time.time() #set Lookup
for _ in range(rounds):
    if(outcome.lower() not in {"yes", "no"}):
        print("Outcome not correct")
end = time.time()
print("final2 took   ", (end-start), "seconds")