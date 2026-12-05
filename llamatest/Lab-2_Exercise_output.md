logo: Adama Science and Technology University seal

## **Adama Science and Technology University**
### **College of Electrical Engineering and Computing**
#### **Department of Computer Science and Engineering**

### <u>**Advanced Programming Lab-2 Exercises**</u>

**Problem-1:** Create a simple multithreaded application that simulates two tasks running concurrently: one printing even numbers and the other printing odd numbers up to a given limit.

You will implement threads using both the Thread class and the Runnable interface.

#### <u>**Tasks:**</u>

1. Create a class ***EvenPrinter*** that extends Thread and overrides the run() method to print even numbers from 0 to 20.
2. Create a class ***OddPrinter*** that implements Runnable and prints odd numbers from 1 to 19 in its run() method.
3. In the main() method, instantiate and start both threads. Ensure the OddPrinter is wrapped in a Thread object.
4. Modify the code to make the threads sleep for 500ms between each print to observe interleaving.

**Problem-2:** Create three threads with different priorities that each perform a CPU-intensive task (e.g., calculating factorials) and observe which one completes first.

Sample Code:

```java
 1
 2 ▸ ▾ public class ThreadPriority {
 3 ▸ ▾ public static void main(String[] args) {
 4
 5           // TODO: Create threads with priorities
 6         }
 7   }
 8   no usages
 9 ▸ class FactorialTask implements Runnable {
10         2 usages
11         private int number;
12         no usages
13 ▸ public FactorialTask(int number) {
14         this.number = number;
15       }
16   public void run() {
17         long fact = 1;
18         for (int i = 1; i <= number; i++) {
19             fact *= i;
20         }
21         System.out.println(Thread.currentThread().getName() + " factorial: " + fact);
22   }
23 }
```

## <u>**Tasks:**</u>

1. In main(), create three threads using FactorialTask with numbers 15, 25, and 35.
2. Set priorities: low (MIN_PRIORITY) for the thread with 15, normal (NORM_PRIORITY) for 25, and high (MAX_PRIORITY) for 35.
3. Start all threads and observe the order of completion. Run multiple times to see variability.
4. Add a iterations in main() to print the priority of each thread before starting.

**Problem-3:** Using a thread pool to manage multiple tasks efficiently, simulating a server handling multiple client requests without creating a new thread for each.

## Sample Code:

```java
 1  ▾ import java.util.concurrent.ExecutorService;
 2      import java.util.concurrent.Executors;
 3
 4  ▶ ▾ public class ThreadPool {
 5  ▶ ▾     public static void main(String[] args) {
 6          // TODO: Set up thread pool and submit tasks
 7      }
 8
 9  ▾ class RequestHandler implements Runnable {
10      2 usages
11  ▾     public RequestHandler(int id) {
12          this.id = id;
13      }
14  ⌆ ▾ public void run() {
15          System.out.println("Handling request " + id + " by "
16                                 + Thread.currentThread().getName());
17      ▾     try {
18          Thread.sleep( millis: 1000);
19      } catch (InterruptedException e) {
20          e.printStackTrace();
21      }}
22
```

## <u>**Tasks:**</u>

1. Create a fixed thread pool with 3 threads.
2. Submit 10 RequestHandler tasks (with IDs 1 to 10) to the pool.
3. Shut down the pool after submitting all tasks.

**Problem-4:** This problem demonstrates race conditions and how to fix them using synchronization. You will simulate a bank account with multiple threads depositing and withdrawing.

## **Sample Code:**

```java
 1 ▶ class BankSynch {
 2 ▶   public static void main(String[] args) {
 3       BankAccount account = new BankAccount();
 4       // TODO: Create and start threads
 5   }}
 4 usages
 6 class BankAccount {
 7   <u>4 usages</u>
 8   private int balance = 0;
 9   // TODO: Add synchronization
10   1 usage
11   public void deposit(int amount) {
12       balance += amount;
13       System.out.println("Deposited: " + amount + ", Balance: " + balance);
14   }
15   1 usage
16   public void withdraw(int amount) {
17       balance -= amount;
18       System.out.println("Withdrew: " + amount + ", Balance: " + balance);
19   }}
no usages
20 class Transaction implements Runnable {
21   3 usages
22   private BankAccount account;
23   private boolean isDeposit;
24   no usages
25   public Transaction(BankAccount account, boolean isDeposit) {
26       this.account = account;
27       this.isDeposit = isDeposit;
28   }
29   public void run() {
30       for (int i = 0; i < 5; i++) {
31           if (isDeposit) {
32               account.deposit( amount: 100);
33           } else {
34               account.withdraw( amount: 100);
35           }}
36 }}
```

## <u>**Tasks:**</u>

1. Create two threads: one for deposits and one for withdrawals.
2. Start them and run to observe potential negative balances (race condition).
3. Synchronize the deposit and withdraw methods to prevent race conditions.

**Problem-5:** Implement the classic Producer-Consumer pattern using an array-based buffer and the wait() and notifyAll() methods to achieve safe inter-thread communication. The producer should wait if the buffer is full, and the consumer should wait if the buffer is empty.

## **Sample Code:**

```java
 1  import java.util.LinkedList;
 2  import java.util.Queue;
 3  
 4  public class ProducerConsumer {
 5      public static void main(String[] args) {
 6          Buffer buffer = new Buffer();
 7          Thread producer = new Thread(new Producer(buffer));
 8          Thread consumer = new Thread(new Consumer(buffer));
 9  
10          producer.start();
11          consumer.start();
12      }
13  }
14  
15  class Buffer {
16      private Queue<Integer> list = new LinkedList<>();
17      private final int CAPACITY = 5;
18  
19      public void produce(int value) throws InterruptedException {
20          synchronized (this) {
21              // TODO: Block (wait) if the list is full (list.size() == CAPACITY)
22              System.out.println("Producer produced: " + value);
23              list.add(value);
24              // TODO: Notify waiting threads (Consumers) that an item is available
25          }
26      }
```

```java
23 ▾    public int consume() throws InterruptedException {
● ▾      synchronized (this) {
25        // TODO: Block (wait) if the list is empty (list.isEmpty())
26
27        int value = list.poll();
28        System.out.println("Consumer consumed: " + value);
29
30        // TODO: Notify waiting threads (Producers) that space is available
31
32        return value;
33      }}
1 usage
34 ▾ | class Producer implements Runnable {
2 usages
35    private Buffer buffer;
1 usage
36    public Producer(Buffer buffer) { this.buffer = buffer; }
37    @Override
38 ⬆ ▾  public void run() {
39    for (int i = 0; i < 15; i++) {
40    ▾      try {
41          buffer.produce(i);
42          Thread.sleep( millis: 100);
43      } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
44    }}
45 ▾ | class Consumer implements Runnable {
2 usages
46    private Buffer buffer;
1 usage
47    public Consumer(Buffer buffer) { this.buffer = buffer; }
48    @Override
49 ⬆ ▾  public void run() {
50    for (int i = 0; i < 15; i++) {
51    ▾      try {
52          buffer.consume();
53          Thread.sleep( millis: 300);
54      } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
55    }}
56
```

## **Task:**

1. Complete the **produce()** and **consume()** methods in the Buffer class by adding the necessary **wait()** and **notifyAll()** calls to implement inter-thread communication.