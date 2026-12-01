from data_structures.linked_queue import LinkedQueue
from data_structures.array_sorted_list import ArraySortedList
from data_structures.bit_vector_set import BitVectorSet

PRIORITY_HIGH = 1
PRIORITY_LOW = 0

DOWNLOAD_TIMEOUT_SECONDS = 3
DOWNLOAD_MAX_ATTEMPTS = 3


def get_current_time():
    """
    You may assume the time complexity of this method is always O(1).
    """
    from time import time
    return int(time()) - 1769930097

class DownloadRequest:
    def __init__(self, identifier, address, good_for, now, priority):
        self.identifier = identifier
        self.address = address
        self.expire_time = good_for + now
        self.priority = priority
        self.attempts = 0
        self.last_started_time = 0
        self.request_time = now
        self.delay_time = None
        

class DownloadManager:       
    def __init__(self):
        self.next_identifier = 1
        self.high_queue = LinkedQueue()
        self.low_queue = LinkedQueue()
        self.retry_queue = LinkedQueue()
        # array sorted list is neccessary for get_median_delay function
        self.sorted_delays = ArraySortedList()
        self.completed_set = BitVectorSet()
       
         
    def download_requested(self, address, good_for: int, priority: int):
        """
            The specification require O(1)
            Analysis: create request under class DownloadRequest takes O(1),
            append method in LinkedQueue takes O(1),
            so the total is O(1).
        """
        now = get_current_time()
        
        request = DownloadRequest(self.next_identifier, address, good_for, now, priority)
        
        if priority == PRIORITY_HIGH:
            self.high_queue.append(request)
        elif priority == PRIORITY_LOW:
            self.low_queue.append(request)
        else:
            raise Exception("The priority is wrong")
        
        self.next_identifier += 1

                   
    def get_next_download(self) -> tuple[int|None, str|None]:
        """
        Requirement:
        The best case time complexity of this function should be O(1) and 
        its worst case should always be better than or equal to O(N).

        Analysis: 
        Best case: O(1) , the logic is first check element in retry_queue, then high_queue,
            and then low_queue. So the best case is that when the first element in retry queue
            is chosen then break the loop. the peek and serve method in LinkedQueue, contain method in BitVectorSet, 
            and comparision are all O(1), so the total is O(1).

        Worst case: O(n), where n is all the elements in retry, low, high queue.
            the worst case go through all the queues, all the related operation of queue is O(1)
            then remove and add methods in sorted_delay are all O(d), where d is the length of sorted_delay,
            because need shifting. but the length of sorted_delay is less than all the elements in retry, low, high queue.
            So the final total is O(n), where n is all the elements in retry, low, high queue.
        """
        now = get_current_time()
        chosen = None
        
        
        # 1. for retry candidate, retry queue has highest priority
        # If it's invalid, delete it directly; if it's valid, select it directly.
        while not self.retry_queue.is_empty():
            request = self.retry_queue.peek()
            
            if request.identifier in self.completed_set:
                self.retry_queue.serve()
                continue
            
            if now > request.expire_time:
                self.retry_queue.serve()
                continue

            if request.attempts >= DOWNLOAD_MAX_ATTEMPTS:
                self.retry_queue.serve()
                continue

            if now - request.last_started_time < DOWNLOAD_TIMEOUT_SECONDS:
                break
            
            chosen = self.retry_queue.serve()
            break
            
            
            # for high candidate
            # 2. If no retry is available, try high priority queue
        if chosen == None:
            while not self.high_queue.is_empty():
                request = self.high_queue.peek()

                if request.identifier in self.completed_set:
                    self.high_queue.serve()
                    continue
                
                
                if now > request.expire_time:
                    self.high_queue.serve()
                    continue

                if request.attempts >= DOWNLOAD_MAX_ATTEMPTS:
                    self.high_queue.serve()
                    continue
                
                if request.attempts == 0 and request.priority == PRIORITY_HIGH:
                    chosen = self.high_queue.serve()
                    break
            

            # for low candidate
            # 3. If no high priority is available, try low priority queue
        if chosen == None:
            while not self.low_queue.is_empty():
                request = self.low_queue.peek()

                if request.identifier in self.completed_set:
                    self.low_queue.serve()
                    continue


                if now > request.expire_time:
                    self.low_queue.serve()
                    continue

                if request.attempts >= DOWNLOAD_MAX_ATTEMPTS:
                    self.low_queue.serve()
                    continue

                if request.attempts == 0 and request.priority == PRIORITY_LOW:
                    chosen = self.low_queue.serve()
                    break
            
        # 4. No download available
        if chosen == None:
            return(None, None)
            
        # 5. update chosen request status
        chosen.attempts += 1
        chosen.last_started_time = now

        # 6. update delay time
        old_delay = chosen.delay_time
        if old_delay is not None:
            self.remove_sorted_delay(old_delay)

        new_delay = now - chosen.request_time
        chosen.delay_time = new_delay
        self.sorted_delays.add(new_delay)

        # 7. Put it into retry queue for possible future retry
        self.retry_queue.append(chosen)

        return (chosen.identifier, chosen.address)
        
    

    # help function
    def remove_sorted_delay(self, value):
        """
            when element in middle of sorted_delay, then binary search takes O(1), 
            then deletion takes O(n/2), total is O(n/2)
            when element in start of sorted_delay, then binary search takes O(log n), 
            deletion takes O(n), total is O(n)
            when element in end of sorted_delay, then binary search takes O(log n), 
            deletion takes O(1), total is O(log n)
            so, best case is O(log n), worst case is O(n), 
            where n is the number of elements in sorted_delay
        """
        high = len(self.sorted_delays) - 1
        low = 0
        index_to_delete = -1

        while low <= high:
            mid = (low + high) // 2
            if self.sorted_delays[mid] == value:
                index_to_delete = mid
                break
            elif self.sorted_delays[mid] < value:
                low = mid + 1
            else:
                high = mid - 1
        
        if index_to_delete != -1:
            self.sorted_delays.delete_at_index(index_to_delete)
    

    def download_completed(self, identifier: int):
       """
            Maintain the time complexity to O(1), 
            the add method in bit_vector_set is O(1)
       """
       self.completed_set.add(identifier)


    def get_median_delay(self) -> float:
        """
            Maintain the time complexity to O(1)
            the following operations in ArraySortedList are O(1)
        """
        n = len(self.sorted_delays)

        if n % 2 == 1:
            return float(self.sorted_delays[n // 2])
        elif n == 0:
            return 0.0
        else:
            return (self.sorted_delays[n // 2 - 1] + self.sorted_delays[n // 2]) / 2


if __name__ == "__main__":
    """
    Write tests for your code here...
    """
    from time import sleep

    ## 1. test priority
    dm = DownloadManager()
    
    dm.download_requested("https://example.com/file1", 10, PRIORITY_LOW)
    dm.download_requested("https://example.com/file2", 10, PRIORITY_HIGH)

        # First download should be the high priority one, so a tuple of (identifier, "https://example.com/file2") is expected
    first_download = dm.get_next_download()
    print(first_download[1])
    assert first_download[1] == "https://example.com/file2"

        # If we wait a few seconds without acknowledging the first download as completed, it means it's timed out
    sleep(5) # program terminate for 5 secs

        # Asking for the next download should give us the same high priority download again
    second_download = dm.get_next_download()
    assert second_download[1] == "https://example.com/file2"

        # set the previous one as completed then test if the later one can be downloaded
    dm.download_completed(first_download[0]) # we need the DownloadRequest data type
    next_download = dm.get_next_download()
    assert next_download[1] == "https://example.com/file1"

    print("priority test passed!")

    ## 2. test the expiry situation
    dm = DownloadManager()
    dm.download_requested("A", 1, PRIORITY_HIGH)
    sleep(2)
    next_download = dm.get_next_download()
    assert next_download == (None, None)

    # 3. test median delay
    dm = DownloadManager()
    dm.download_requested("A", 10, PRIORITY_HIGH)
    sleep(1)
    dm.get_next_download()

    dm.download_requested("B", 10, PRIORITY_HIGH)
    sleep(2)
    dm.get_next_download()

    result = dm.get_median_delay()
    print(result)
    assert result == 1.5

    print("expiry situation test passed!")

    ## 4. test priorities of mutiple retries
    dm = DownloadManager()
    
    dm.download_requested("A", 10, PRIORITY_HIGH)
    dm.download_requested("B", 10, PRIORITY_HIGH)

    # A starts
    first = dm.get_next_download()
    assert first[1] == "A"

    sleep(1)

    # B starts
    second = dm.get_next_download()
    assert second[1] == "B"

    sleep(3)

    # both two are time out, can retry
    third = dm.get_next_download()
    assert third[1] == "A"

    print("mutiple retries priority test passed!")



