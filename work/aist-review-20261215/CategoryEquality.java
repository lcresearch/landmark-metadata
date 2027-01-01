import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import org.tensorflow.lite.support.label.Category;

/** Host-only comparison with the Support 0.4.4 implementation. */
public final class CategoryEquality {
    private static void check(int position, Category wrapper, Category task) {
        if (wrapper.getIndex() != -1 || task.getIndex() != position
                || !wrapper.getLabel().equals(task.getLabel())
                || !wrapper.getDisplayName().equals(task.getDisplayName())
                || Float.floatToRawIntBits(wrapper.getScore()) != Float.floatToRawIntBits(task.getScore())) {
            throw new AssertionError("Expected aligned labels and score bits at " + position);
        }
        Category indexed = Category.create(wrapper.getLabel(), wrapper.getDisplayName(),
                wrapper.getScore(), position);
        if (wrapper.equals(task) || task.equals(wrapper)
                || !indexed.equals(task) || !task.equals(indexed)) {
            throw new AssertionError("Unexpected equality result at " + position);
        }
    }

    public static void main(String[] args) throws Exception {
        if (args.length == 0) {
            check(0, new Category("example", 0.5f), Category.create("example", "", 0.5f, 0));
            System.out.println("Synthetic pair unequal, equal after copying with index 0.");
            return;
        }
        if (args.length != 1 || !"--recorded".equals(args[0])) {
            throw new IllegalArgumentException("Use no arguments or --recorded");
        }

        // check_categories.py sends one row per wrapper position, in original order.
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        int count = 0;
        for (String line; (line = in.readLine()) != null; count++) {
            String[] row = line.split("\t", -1);
            if (row.length != 6) throw new IllegalArgumentException("Malformed row " + count);
            Category wrapper = new Category(row[0], Float.intBitsToFloat(Integer.parseInt(row[1])));
            Category task = Category.create(row[2], row[3], Float.intBitsToFloat(Integer.parseInt(row[4])),
                    Integer.parseInt(row[5]));
            check(count % 1000, wrapper, task);
        }
        if (count != 8000) throw new AssertionError("Unexpected pair count " + count);
        System.out.println(count + " recorded pairs unequal, all equal after copying with position as index.");
    }
}
