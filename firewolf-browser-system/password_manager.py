from data_structures.linked_list import LinkedList
from data_structures.array_list import ArrayList

class Account:
    def __init__(self, website, username):
        self.website = website
        self.username = username
        self.current_password = None
        self.password_history = LinkedList()
        self.current_pin = None
        self.pin_history = LinkedList()

class PasswordManager:
    def __init__(self, max_passwords_per_account):
        self.max_passwords_per_account = max_passwords_per_account
        self.size = 0
        self.buckets_number = 1
        # buckets is an ArrayList and then the elements inside are LinkedList
        self.buckets = ArrayList(self.buckets_number)
        # _setitem_ functions require the index less than the length of ArrayList
        for _ in range(self.buckets_number):
            self.buckets.append(LinkedList())


    def find_index_of_bucket(self, website, username) -> int:
        """
            the time complexity is O(1),
            abs, hash() all take O(1)
        """
        # Take absolute value because hash value could be negative
        return abs(hash((website, username)) % self.buckets_number)


    def find_account(self, website, username):
        """
            the logic is that the total number of accounts is N,
            then we have accounts stored inside each bucket, so the numeber
            of buckets is √N, and account inside each bucket is √N.

            Assuming the comparison is O(1), 

            Best Case: finding index of bucket is O(1),
                then when traversing the bucket, if the account is the first one, 
                then it is O(1). so total is O(1)

            Worst Case: traverse all accounts in the bucket, then it is O(√N), 
            where N is the total number of accounts
        """
        index = self.find_index_of_bucket(website, username)
        bucket = self.buckets[index]

        for acc in bucket:
            if acc.username == username and acc.website == website:
                return acc
        return None
    

    # check if it is needed to rehash, reallocate buckets
    def rehash_if_needed(self):
        if self.size > self.buckets_number ** 2:
            self.rehash()


    # if the size affact the efficiency then we need to rehash
    def rehash(self):
        """
            collect all accounts is O(N), where N is the number of accounts
            create ArrayList is O(√N), buckets_number is √N
            traverse all accounts in the bucket, then it is O(√N), 
            where N is the total number of accounts
            reallocate all accounts is O(N).

            the best and worst case are both O(N), where N is the number of accounts
        """
        # gather all accounts
        all_accounts = LinkedList() # when adding element to the tail is O(1)
        for bucket in self.buckets:
            for acc in bucket:
                all_accounts.append(acc)
        
        # allocate new buckets
        self.buckets_number = max(1, int((self.size ** 0.5) * 2))
        self.buckets = ArrayList(self.buckets_number)
        for _ in range(self.buckets_number):
            self.buckets.append(LinkedList())

        # reallocate accounts
        for acc in all_accounts:
            index = self.find_index_of_bucket(acc.website, acc.username)
            self.buckets[index].append(acc)


    def set_password(self, website, username, password):
        """
            the logic is : in order to reduce the time complexity, I create
            buckets which has LinkedList to store accounts.

            Best Case: O(1)
                the account already exist and found in the very beginning of the 
                linkedlist, and the password is not used before, 
                then we can set password in O(1), 
                because password history is null, so don't need to traverse

            Worst Case: O(N + max_passwords_per_account) where N is the number of all accounts
                the worst case of find account is O(√N),where N is the number of all accounts
                then trigger rehash, takes O(N), where N is the number of all accounts
                then when set password, we need to traverse the password history to check if it is used before,
                takes O(max_passwords_per_account)
                finally trim password history takes O(max_passwords_per_account)
                so the total is O(N + max_passwords_per_account) where N is the number of all accounts
        
        """
        acc = self.find_account(website, username)

        # if there is no account, then create a new one
        if acc is None:
            acc = Account(website, username)
            index = self.find_index_of_bucket(website, username)
            self.buckets[index].append(acc)
            self.size += 1
            # check if the size exceed and affect efficiency
            self.rehash_if_needed()

         # check the account, if the password has been used or not
        if self.password_used(acc, password):
            raise ValueError("Password has been used")
        
        # change password
        acc.current_password = password
        acc.password_history.append(password)

        # maintain the length of password history
        self.trim_password_history(acc)

   
    def password_used(self, acc, password) -> bool:
        """
            the time complexity is O(max_passwords_per_account),
            Assuming comparison is O(1)
            traverse the password history
        """
        for p in acc.password_history:
            if password == p:
                return True
        return False 
    

    def trim_password_history(self, acc):
        """
            the time complexity is O(max_passwords_per_account),
            need traverse password history and shifting in delet_at_index method
        """
        count = 0
        # use the iterator in LinkedList password history
        for _ in acc.password_history:
            count += 1
        
        if count > self.max_passwords_per_account:
            # delete the head node
            acc.password_history.delete_at_index(0)
    
    
    def get_password(self, website, username) -> str:
        """
            Best case: O(1)
            the best case of find_account is O(1), has been analysed above
            then checking if it is None takes O(1), when traversing the bucket, 
            if the account is the first one, then it is O(1). 

            Worst Case:  O(√N), where N is the number of all accounts,
            traverse all accounts in the bucket, then it is O(√N), 
            where N is the total number of accounts
        
        """
        acc = self.find_account(website, username)
        if acc is None or acc.current_password is None:
            raise ValueError("No password is found")
        return acc.current_password


    def set_pin(self, website, username, pin):
        """
            similar to set_password
            best case: O(1)
                the account already exist and found in the very beginning of the 
                linkedlist, and the pin is not used before, 
            worst case: O(N + max_pin_per_account) where N is the number of all accounts
                see above
        """
        acc = self.find_account(website, username)

        if acc is None:
            acc = Account(website, username)
            index = self.find_index_of_bucket(website, username)
            self.buckets[index].append(acc)
            self.size += 1
            self.rehash_if_needed()

        if self.pin_used(acc, pin):
            raise ValueError("pin has been used before")
        
        acc.current_pin = pin
        acc.pin_history.append(pin)
        

    def pin_used(self, acc, pin):
        for p in acc.pin_history:
            if p == pin:
                return True
        return False
            
    
    def get_pin(self, website, username):
        acc = self.find_account(website, username)

        if acc is None or acc.current_pin is None:
            raise ValueError("the pin not exist")
        return acc.current_pin


if __name__ == "__main__":
    """
    Write tests for your code here...
    """
    pm = PasswordManager(10)
    
    # test set and get password
    pm.set_password("A", "username_1", "abcd")
    pm.set_password("A", "username_2", "1234")
    pm.set_password("A", "username_1", "1234")
    pm.set_password("B", "username_1", "abcd")

    try:
        pm.set_password("A", "username_1", "abcd")
        # if set the duplicate password then it will raise error, 
        # then skip the next line
        assert False
    except ValueError:
        print("set and get password test is successful")


    # get password with unknown website test
    assert pm.get_password("A", "username_1") == "1234"
    assert pm.get_password("B", "username_1") == "abcd"
    try:
        pm.get_password("C", "username_1")
        assert False
    except ValueError:
        print("get password with unknown website test is successful") 


    # test set and get pin
    pm.set_pin("A", "username_1", 1234)
    pm.set_pin("A", "username_2", 4321000)
    
    try:
        pm.set_pin("A", "username_1", 1234)
        assert False
    except ValueError:
        print("set and get pin test is successful")

    assert pm.get_pin("A", "username_1") == 1234
    assert pm.get_pin("A", "username_2") == 4321000

# Password history overload test
pm2 = PasswordManager(max_passwords_per_account = 3)
pm2.set_password("site", "user", "p1")
pm2.set_password("site", "user", "p2")
pm2.set_password("site", "user", "p3")
pm2.set_password("site", "user", "p4") # history will be p2, p3, p4

pm2.set_password("site", "user", "p1") # p1 is not in the history so it is fine

try:
    pm2.set_password("site", "user", "p3") # p2 will not be in the history so it will raise error
    assert False # if execute this line, then there is error
except ValueError:
    print("password history overload test passed!")

# pin history no overload test
pm2.set_pin("site", "user", 1111)
pm2.set_pin("site", "user", 2222)
pm2.set_pin("site", "user", 3333)
pm2.set_pin("site", "user", 4444) # pin history 1111, 2222, 3333, 4444

try:
    pm2.set_pin("site", "user", 3333)
    assert False
except ValueError:
    print("pin history no overload test passed!")

# account set but not set pin
pm3 = PasswordManager(5)
pm3.set_password("web", "alice", "secret")

try:
    pm3.get_pin("web", "alice")
    assert False
except ValueError:
    print("account set but not set pin test is successful")

# No password to get
try:
    pm3.get_password("web", "george")
    assert False
except ValueError:
    print("no password to get test is successful")

# test rehash
pm4 = PasswordManager(5)

for i in range(100): # when create 100 accounts, there will be at least 4 rehash
    pm4.set_password(f"site{i%10}", f"user{i}", f"password{i}")

# if the rehash is successful, then we can get the password correctly as before
assert pm4.get_password("site1", "user1") == "password1"
assert pm4.get_password("site5", "user15") == "password15"

print("rehash test passed!")
