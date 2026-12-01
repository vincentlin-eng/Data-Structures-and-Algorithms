from data_structures.linked_stack import LinkedStack
from data_structures.array_sorted_list import ArraySortedList

class NavigationManager:
    def __init__(self):
        self.current_address = None
        self.back_stack = LinkedStack()
        self.forward_stack = LinkedStack()
        self.prefix_counter = ArraySortedList()


    def get_current_address(self):
        return self.current_address

    def go_to(self, address):
        """
        Best Case Scenario: When current_address = None, hence no push operation in back_stack is required.
            Clearing the forward_stack is done in O(1). Prefix counter modification
            will depend on the length of prefix_counter. When occur the best case in update_prefix_counter function,
            then the total best case will be O(1)

        Worst Case Scenario: For every prefix generated, insertion operations 
            (get_index, delete_at_index and add operations)
            in the ArraySortedList will be required and this can take O(n) due to shifting, 
            where n is number of elements in prefix_counter
        """
        temp = self.current_address
        
        # if current address is none, then directly go to 
        # if not none, save the current address first
        if self.current_address != None: 
            self.back_stack.push(temp)
        
        self.current_address = address

        # clear forward stack, we won't go original route
        self.forward_stack.clear()

        # only when call go_to function then we will update prefix counter
        self.update_prefix_counter(address)
        
    
    def back_button_pressed(self):
        """
        It first verifies if back_stack is empty, and if not, then it shifts the present address onto forward_stack 
        and fetches the prior address from back_stack.

        The operations is_empty(), push(), and pop() within LinkedStack all have O(1) complexity.

        Best case: O(1) when the stack is empty.
        Worst case: O(1) when push and pop operations occur.
        """
        
        # save current address for forward, then address go back  
        if not self.back_stack.is_empty():
            self.forward_stack.push(self.current_address)
            self.current_address = self.back_stack.pop()
        else:
            self.current_address = None
    

    def forward_button_pressed(self):
        """
        It determines if the forward_stack is empty; if not, the address is added to the back_stack, 
        and the next address is fetched from the forward_stack.

        The LinkedStack functions such as is_empty(), push(), and pop() are executed in constant time.

        Best case: O(1) since the stack is empty.
        Worst case: O(1) since push and pop actions are made.        
        """
        # save current address for going back, then address go forward
        if not self.forward_stack.is_empty():
            self.back_stack.push(self.current_address)
            self.current_address = self.forward_stack.pop()
        
    
     # define a helper function to get index in prefix counter
    def get_index_in_prefix_counter(self, prefix) -> int:
        """
            Best Case Scenario: When the prefix is found at the middle of the list on the first comparison, 
                the function will return with O(1) complexity.

            Worst Case Scenario: if the target prefix not exist or at the end of prefix_counter,
                in this case, the function will fo through the whole binary search,
                causing the search interval to be halved each iteration, resulting in at most log₂(n) steps, 
                where n is the number of elements of prefix_counter.

        """
        start = 0
        end = len(self.prefix_counter) - 1

        while start <= end:
            mid = (start + end) // 2
            mid_prefix = self.prefix_counter[mid][0]

            if mid_prefix == prefix:
                return mid
            
            elif mid_prefix < prefix:
                start = mid + 1
            
            elif mid_prefix > prefix:
                end = mid - 1
        
        return -1
    

    def update_prefix_counter(self, address):
        """
            Best case: O(1) when the address has only one prefix, and prefix_counter is None
            in this case, no elements need to be shifted.

            Worst case: O(n), where n is the length of prefix_counter.
            the parts in address usually will not be so long, can be considered as constant,
            get_index, delete_at_index and add operations will all cause elements inside shifting, so O(n)
        """
        # split the address 
        parts = address.split("/")
        
        # splits the address into several prefixes and compare with prefix_counter
        # check is it exist or not, but tuple is immutable so can only delete old one and add new one
        for i in range(len(parts)):
            prefix = "/".join(parts[:i+1])
            
            index = self.get_index_in_prefix_counter(prefix)

            if index == -1:
                self.prefix_counter.add((prefix, 1))
            else:
                old_item = self.prefix_counter.delete_at_index(index)
                new_item = (prefix, old_item[1] + 1)
                self.prefix_counter.add(new_item)
    
    
    
    def report_address_prefix_count(self, address_prefix):
        """
        Use binary search to find the prefix in the ArraySortedList.
        Accessing the element inside ArraySortedList is O(1).

        Best case: O(1), when the prefix is found at the middle on the first comparison.
        Worst case: O(log n), where n is the number of elements of prefix_counter.
        
        """
        # find the index of the the prefix that we want in address_prefix
        index = self.get_index_in_prefix_counter(address_prefix) # binary search function
        
        if index != -1:
            return self.prefix_counter[index][1]
        return 0
        
        

if __name__ == "__main__":
    nav = NavigationManager()
# test the back stack on empty stack
    try:
        nav.back_button_pressed()
        assert False
    except Exception:
        assert True
# test the current address  
    nav.go_to("google.com")
    nav.go_to("github.com")
    nav.go_to("monash.edu")
    print(nav.get_current_address())  # monash.edu
    nav.back_button_pressed()
    print(nav.get_current_address())  # github.com
    nav.forward_button_pressed()
    print(nav.get_current_address())  # monash.edu

    # Assertions are a great way of testing your code without checking the print outputs.
    assert nav.get_current_address() == "monash.edu"

    # Continue testing your code...
    # test report prefix counter and back botton
    nav.go_to("https://monash.edu")
    nav.go_to("https://google.com")
    nav.go_to("https://google.com/maps")
    nav.go_to("https://github.com")
    nav.back_button_pressed() # https://google.com/maps
    nav.back_button_pressed() # https://google.com
    
    
    assert nav.get_current_address() == "https://google.com"
    assert nav.report_address_prefix_count("https://google.com") == 2

    # test forward stack is clearing after visiting a new page
    nav.go_to("https://google.com/search?q=what+is+python")
    nav.back_button_pressed() # https://google.com
    nav.back_button_pressed() # https://monash.edu
    nav.go_to("https://google.com")

    try:
        nav.forward_button_pressed()
        assert False
    except Exception:
        assert True
    
    # test if the prefix is not found
    nav.go_to("https://handbook.monash.edu") 
    nav.go_to("https://monash.edu/it")
    nav.go_to("https://monash.edu/it/future-students/undergraduate")
    nav.go_to("https://monash.edu/it")

    assert nav.report_address_prefix_count("https://monash.edu") == 4
    assert nav.report_address_prefix_count("NotValidAddress") == 0
    assert nav.report_address_prefix_count("https://google.com/maps") == 1
    assert nav.report_address_prefix_count("https:") == 10

    

