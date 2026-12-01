from data_structures import ArrayR
from data_structures import LinkedQueue
from data_structures import ArrayList

class PageManager:
    def __init__(self, original_page: ArrayR):
        """
        Don't change this method.
        Only implement the other functions.
        """
        self.single_page: ArrayR = self.generate_single_page(original_page)
    
    def generate_single_page(self, page):
        """
        E = total number of elements including strings and nested arrays in the original page.
        Algorithm: Breadth-first traversal using a queue. Each element is visited exactly once.
        Queue operations are O(1). ArrayList append is O(1).
        Final conversion to ArrayR.

        Best Case: O(1), O(E), where E = 1
        Worst case: O(E), E is total number of elements including strings and 
        nested arrays in the original page.

        """
        result = ArrayList()
        pages_to_visit = LinkedQueue()

        pages_to_visit.append(page)

        while not pages_to_visit.is_empty():
            current_page = pages_to_visit.serve()
            for i in range(len(current_page)):
                item = current_page[i]
                if isinstance(item, str):
                    result.append(item)
                else:
                    pages_to_visit.append(item)
        # create an ArrayR from a list
        return ArrayR.from_list(result)
    

    def semi_sorted_word_iterator(self, page):
        """
        N = number of words in the flattened page.
        Processing the first two words: O(1)
        Looping over the remaining N-2 words: each iteration performs O(1) operations
        including array accesses, length comparisons, and appends
        Each word is processed exactly once, and each operation inside the loop takes O(1).
        totally, O(N) in both best and worst case.

        """
        # from page get words
        if page == None: # if did not input new page
            words = self.single_page
        else:
            words = self.generate_single_page(page)

        # arrange words
        # first we have to arrabge the first two words
        n = len(words)
        head = ArrayList()
        tail = ArrayList()

        w1 = words[0]
        w2 = words[1]

        if len(w1) <= len(w2):
            tail.append(w1)
            tail.append(w2)
        else:
            tail.append(w2)
            tail.append(w1)

        # then arrange the rest words
        for i in range(2, n):
            word = words[i]

            # determine the first and last word, the boundary
            if len(head) == 0 :
                first_word = tail[0]
            else:
                first_word = head[len(head) - 1]

            if len(tail) == 0:
                last_word = head[0]
            else:
                last_word = tail[len(tail) - 1]
            
            # compare the current word with boundary
            if abs(len(word) - len(first_word)) < abs(len(word) - len(last_word)):
                head.append(word)
            else:
                tail.append(word)

        class SemiSortedIterator:
            def __init__(self, head, tail):
                self.head = head
                self.tail = tail
                self.count = 0
                self.total = len(head) + len(tail)

            def __iter__(self):
                return self
            
            def __next__(self):
                if self.count >= self.total:
                    raise StopIteration
                if self.count < len(self.head):
                    word = self.head[len(self.head) - 1 - self.count]
                else:
                    word = self.tail[self.count - len(self.head)]
                
                self.count += 1
                return word
        
        return SemiSortedIterator(head, tail)

    
    def is_page_ai(self, pattern: str):
        """
            n = number of words in the flattened page
            m = number of tokens in the pattern.
            The logic is  algorithm uses a greedy matching with backtracking for '*' tokens.
            Worst case: 
                O(m * n)
                heavy backtracking, the pointer i may be reset multiple times, 
                leading to a total of O(m * n) comparisons.

            Best Case: 
                O(n) where n = number of words in the flattened page
                no backtracking occurs , Each word in the page is visited at most once,
                and each token is consumed once.
                originaly it is O(m+n) but usually n >= m
        """
        # split pattern into tokens and get page words
        tokens = pattern.split()
        flat_page = self.single_page
        m = len(tokens)
        n = len(flat_page)

        # create pointers to compare and backtracking
        i = 0 
        j = 0
        star_pointer = -1 # initialise the pointer into an invalid one
        match_pointer = 0

        # go to main loop
        while i < n:
            if j < m and (tokens[j] == "*" or tokens[j] == flat_page[i]):
                # meet "*"
                if tokens[j] == "*":
                    star_pointer = j
                    match_pointer = i
                    j += 1
                # match
                else:
                    j += 1
                    i += 1
                # meet "*" before and backtrack
            elif star_pointer != -1:
                j = star_pointer + 1
                match_pointer += 1
                i = match_pointer
                # didn't match and no "*" before
            else:
                return False
        
        # check if there are "*" left in the end of tokens
        # write j<m first to prevent tokens[j] == "*" occuring indexerror
        # and can not get the final result
        while j < m and tokens[j] == "*": 
            j += 1
        # in case of the situation that there is token after "*" in the end of pattern
        return j == m
                


if __name__ == "__main__":
    """
    Write tests for your code here...
    """
    # create nested page
    page = ArrayR.from_list([
    "Page", "level", "one",
    "link", ArrayR.from_list([
        "Page", "level", "two", "link", ArrayR.from_list(["Page", "level", "three"]),
        "more", "of", "level", "two", "another", "link", ArrayR.from_list(["Last", "page!"]),
        "and", "end", "of", "page", "two"
    ]),
    "end"
])

    
    PM = PageManager(page)
    
    # 1. test generate_single_page function
    expected = ["Page", "level", "one", "link", "end", 
                "Page", "level", "two", "link", "more", "of", "level", "two","another", "link", "and", "end", "of", "page", "two", 
                "Page", "level", "three", 
                "Last", "page!"]
    
    reality = PM.generate_single_page(page)

    for i in range(len(expected)):
        assert reality[i] == expected[i]

    print("generate_single_page test passed!")

    # 2. test semi_sorted_word_iterator
    small_page = ArrayR.from_list(["short", "words", "and", "long", "words", "it", "doesn't", "fully", "sort"])
    pm_small = PageManager(small_page)
    
    iterator = pm_small.semi_sorted_word_iterator(None)
    
    result = ArrayList()
    for word in iterator:
        result.append(word)

    expected2 = ArrayR.from_list(["sort", "fully", "doesn't", "words", "short", "words", "and", "long", "it"])

    for i in range(len(result)):
        assert expected2[i] == result[i]
    
    print("semi_sorted_word_iterator function test passed!")

    # is_page_ai function test
    oringal_page = PM.single_page

    # case 1: "I * am AI" matches ["I", "hehe", "am", "AI"]
    PM.single_page = ArrayR.from_list(["I", "hehe", "am", "AI"])
    assert PM.is_page_ai("I * am AI") == True

    # case 2: no "*"
    assert PM.is_page_ai("I am AI") == False

    # case 3: "* * I am * AI" matches ["No,", "I", "am", "not", "AI"]
    PM.single_page = ArrayR.from_list(["No,", "I", "am", "not", "AI"])
    assert PM.is_page_ai("* * I am * AI") == True

    # case 4: add ending word
    PM.single_page = ArrayR.from_list(["No,", "I", "am", "not", "AI", "yet"])
    assert PM.is_page_ai("* * I am * AI") == False

    # case 5: exact match
    PM.single_page = ArrayR.from_list(["I", "am", "AI"])
    assert PM.is_page_ai("I am AI") == True

    # case 6: No asterisks at the beginning, but contains extra words.
    PM.single_page = ArrayR.from_list(["Yes", "I", "am", "AI"])
    assert PM.is_page_ai("I * am AI") == False

    print("is_page_ai function test passed!")

    # recover PM.single_page
    PM.single_page = oringal_page

    print("All tests passed!")