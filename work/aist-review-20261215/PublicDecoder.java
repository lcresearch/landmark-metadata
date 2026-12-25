import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.List;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;
import org.tensorflow.lite.DataType;
import org.tensorflow.lite.support.common.FileUtil;
import org.tensorflow.lite.support.label.Category;
import org.tensorflow.lite.support.label.TensorLabel;
import org.tensorflow.lite.support.tensorbuffer.TensorBuffer;

/** Host check of the Support decoder on caller-pinned packages and synthetic scores. */
public final class PublicDecoder {
    private static final int CLASSES = 1000;
    private static final String LABEL_FILE = "labels_without_background.txt";
    private static final String DELETION_ERROR = "Label number 999 mismatch the shape on axis 1";

    private static List<String> loadLabels(String model) throws IOException {
        try (ZipFile zip = new ZipFile(model)) {
            ZipEntry entry = zip.getEntry(LABEL_FILE);
            if (zip.size() != 1 || entry == null || entry.isDirectory()) {
                throw new IOException("Expected only " + LABEL_FILE);
            }
            try (InputStream stream = zip.getInputStream(entry)) {
                return FileUtil.loadLabels(stream);
            }
        }
    }

    public static void main(String[] args) throws IOException {
        if (args.length != 2) {
            throw new IllegalArgumentException("Usage: PublicDecoder model.tflite ImageNetLabels.txt");
        }
        List<String> labels = loadLabels(args[0]);
        List<String> reference = Files.readAllLines(Paths.get(args[1]), StandardCharsets.UTF_8);
        if (reference.size() != CLASSES + 1 || !"background".equals(reference.get(0))) {
            throw new IllegalArgumentException("Expected background followed by 1000 labels");
        }

        // The ascending scores distinguish tensor order from descending rank.
        float[] scores = new float[CLASSES];
        for (int i = 0; i < CLASSES; i++) {
            scores[i] = i / 1024.0f;
        }
        scores[6] = scores[5];
        TensorBuffer tensor = TensorBuffer.createFixedSize(new int[] {1, CLASSES}, DataType.FLOAT32);
        tensor.loadArray(scores);

        TensorLabel decoder;
        try {
            decoder = new TensorLabel(labels, tensor);
        } catch (IllegalArgumentException e) {
            if (labels.size() != 999 || e.getClass() != IllegalArgumentException.class
                    || !DELETION_ERROR.equals(e.getMessage())) {
                throw e;
            }
            System.out.println("{\"labels\":999,\"stage\":\"TensorLabel\","
                    + "\"outcome\":\"IllegalArgumentException\",\"reference_mismatches\":null}");
            return;
        }
        if (labels.size() != CLASSES) {
            throw new IllegalStateException("Constructor accepted " + labels.size() + " labels");
        }
        List<Category> categories = decoder.getCategoryList();
        if (categories.size() != CLASSES) {
            throw new IllegalStateException("Unexpected category count " + categories.size());
        }
        int mismatches = 0;
        for (int i = 0; i < CLASSES; i++) {
            Category category = categories.get(i);
            if (category.getIndex() != -1 || !labels.get(i).equals(category.getLabel())
                    || Float.floatToRawIntBits(scores[i]) != Float.floatToRawIntBits(category.getScore())) {
                throw new IllegalStateException("Unexpected category at position " + i);
            }
            if (!reference.get(i + 1).equals(category.getLabel())) {
                mismatches++;
            }
        }
        System.out.println("{\"labels\":1000,\"stage\":\"getCategoryList\","
                + "\"outcome\":\"returned\",\"reference_mismatches\":" + mismatches + "}");
    }
}
