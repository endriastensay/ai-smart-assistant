import java.io.*;
import java.util.*;

/** A participant with a unique ID, a name, and selected lottery numbers. */
class Participant {
    private final String id;
    private final String name;
    private final Set<Integer> numbers; // sorted, no duplicates

    Participant(String id, String name, Set<Integer> numbers) {
        this.id = id;
        this.name = name;
        this.numbers = new TreeSet<>(numbers);
    }

    String getId() { return id; }
    String getName() { return name; }
    Set<Integer> getNumbers() { return numbers; }

    int countMatches(Set<Integer> winning) {
        int count = 0;
        for (int n : numbers) if (winning.contains(n)) count++;
        return count;
    }

    /** File format: id|name|n1 n2 n3 ... */
    String toFileLine() {
        StringBuilder sb = new StringBuilder();
        for (int n : numbers) sb.append(n).append(' ');
        return id + "|" + name + "|" + sb.toString().trim();
    }

    static Participant fromFileLine(String line) {
        String[] parts = line.split("\\|", 3);
        if (parts.length < 3) return null;
        Set<Integer> nums = new TreeSet<>();
        for (String s : parts[2].trim().split("\\s+")) nums.add(Integer.parseInt(s));
        return new Participant(parts[0], parts[1], nums);
    }

    @Override
    public String toString() {
        return "ID: " + id + " | Name: " + name + " | Numbers: " + numbers;
    }
}

/** Keeps participants in a Java collection (LinkedHashMap) and persists them to a file. */
class ParticipantRepository {
    private final Map<String, Participant> participants = new LinkedHashMap<>();
    private final String fileName;

    ParticipantRepository(String fileName) {
        this.fileName = fileName;
        load();
    }

    boolean exists(String id) { return participants.containsKey(id); }
    Participant find(String id) { return participants.get(id); }
    Collection<Participant> all() { return participants.values(); }

    void add(Participant p) {
        participants.put(p.getId(), p);
        try (PrintWriter out = new PrintWriter(new FileWriter(fileName, true))) {
            out.println(p.toFileLine());
        } catch (IOException e) {
            System.out.println("Warning: could not save to file: " + e.getMessage());
        }
    }

    private void load() {
        File f = new File(fileName);
        if (!f.exists()) return;
        try (BufferedReader in = new BufferedReader(new FileReader(f))) {
            String line;
            while ((line = in.readLine()) != null) {
                if (line.trim().isEmpty()) continue;
                try {
                    Participant p = Participant.fromFileLine(line);
                    if (p != null) participants.put(p.getId(), p);
                } catch (NumberFormatException ignored) {
                    // skip corrupted line
                }
            }
        } catch (IOException e) {
            System.out.println("Warning: could not read file: " + e.getMessage());
        }
    }
}

public class Lottery {
    // ---- Configuration ----
    static final int PICK_COUNT = 6;         // numbers each participant selects / numbers drawn
    static final int MIN_NUMBER = 1;         // predefined range (inclusive)
    static final int MAX_NUMBER = 49;
    static final int REQUIRED_MATCHES = 6;   // matches needed to be a winner
    static final String DATA_FILE = "participants.txt";

    private static final Scanner scanner = new Scanner(System.in);
    private static final ParticipantRepository repo = new ParticipantRepository(DATA_FILE);
    private static Set<Integer> winningNumbers = null;

    public static void main(String[] args) {
        System.out.println("=== Simple Lottery Application ===");
        while (true) {
            System.out.println("\n1. Register participant");
            System.out.println("2. Generate winning numbers");
            System.out.println("3. Identify winners");
            System.out.println("4. Show lottery results");
            System.out.println("5. Search participant by ID");
            System.out.println("6. List all participants");
            System.out.println("0. Exit");
            System.out.print("Choose: ");
            switch (scanner.nextLine().trim()) {
                case "1": registerParticipant(); break;
                case "2": generateWinningNumbers(); break;
                case "3": identifyWinners(); break;
                case "4": showResults(); break;
                case "5": searchParticipant(); break;
                case "6": listParticipants(); break;
                case "0": System.out.println("Goodbye!"); return;
                default: System.out.println("Invalid choice.");
            }
        }
    }

    // 1 & 2. Registration + number selection
    static void registerParticipant() {
        String id;
        while (true) {
            System.out.print("Enter unique ID: ");
            id = scanner.nextLine().trim();
            if (id.isEmpty() || id.contains("|")) System.out.println("ID cannot be empty or contain '|'.");
            else if (repo.exists(id)) System.out.println("That ID is already registered.");
            else break;
        }

        System.out.print("Enter name: ");
        String name = scanner.nextLine().trim().replace("|", "");
        if (name.isEmpty()) name = "Unknown";

        Set<Integer> numbers = readNumbers();
        repo.add(new Participant(id, name, numbers));
        System.out.println("Registered: " + repo.find(id));
    }

    static Set<Integer> readNumbers() {
        while (true) {
            System.out.printf("Select %d different numbers between %d and %d (separated by spaces): ",
                    PICK_COUNT, MIN_NUMBER, MAX_NUMBER);
            String[] tokens = scanner.nextLine().trim().split("\\s+");
            Set<Integer> chosen = new TreeSet<>();
            String error = null;

            for (String t : tokens) {
                int n;
                try {
                    n = Integer.parseInt(t);
                } catch (NumberFormatException e) {
                    error = "'" + t + "' is not a valid number.";
                    break;
                }
                if (n < MIN_NUMBER || n > MAX_NUMBER) {
                    error = n + " is outside the range " + MIN_NUMBER + "-" + MAX_NUMBER + ".";
                    break;
                }
                if (!chosen.add(n)) {
                    error = "Duplicate number " + n + " is not allowed.";
                    break;
                }
            }
            if (error == null && chosen.size() != PICK_COUNT)
                error = "You must select exactly " + PICK_COUNT + " numbers.";

            if (error == null) return chosen;
            System.out.println("Error: " + error);
        }
    }

    // 3. Winning number generation
    static void generateWinningNumbers() {
        List<Integer> pool = new ArrayList<>();
        for (int i = MIN_NUMBER; i <= MAX_NUMBER; i++) pool.add(i);
        Collections.shuffle(pool);                       // guarantees uniqueness
        winningNumbers = new TreeSet<>(pool.subList(0, PICK_COUNT));
        System.out.println("Winning numbers: " + winningNumbers);
    }

    // 4. Winner identification
    static void identifyWinners() {
        if (!requireDraw()) return;
        boolean found = false;
        System.out.println("Winning numbers: " + winningNumbers);
        for (Participant p : repo.all()) {
            int matches = p.countMatches(winningNumbers);
            if (matches >= REQUIRED_MATCHES) {
                System.out.println("WINNER -> " + p + " (matched " + matches + ")");
                found = true;
            }
        }
        if (!found) System.out.println("No winners this round.");
    }

    // 5. Lottery results
    static void showResults() {
        if (!requireDraw()) return;
        System.out.println("Winning lottery numbers: " + winningNumbers);
    }

    // 6. Search participant
    static void searchParticipant() {
        System.out.print("Enter participant ID: ");
        Participant p = repo.find(scanner.nextLine().trim());
        System.out.println(p != null ? p.toString() : "No participant found with that ID.");
    }

    static void listParticipants() {
        if (repo.all().isEmpty()) {
            System.out.println("No participants registered.");
            return;
        }
        for (Participant p : repo.all()) System.out.println(p);
    }

    static boolean requireDraw() {
        if (winningNumbers == null) {
            System.out.println("Generate the winning numbers first (option 2).");
            return false;
        }
        return true;
    }
}