package upp.comments;

import io.camunda.client.annotation.JobWorker;
import io.camunda.client.annotation.Variable;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import org.springframework.stereotype.Component;

@Component
public class WordCheckWorker {

    private static final Path WORDS_FILE = Path.of("banned-words.txt").toAbsolutePath();

    @JobWorker(type = "word-check")
    public Map<String, Object> checkWords(@Variable String text) throws IOException {
        String lower = text.toLowerCase();
        List<String> found = Files.readAllLines(WORDS_FILE).stream()
                .map(String::trim)
                .filter(w -> !w.isBlank() && lower.contains(w.toLowerCase()))
                .toList();
        return Map.of("banned", !found.isEmpty(), "found", found);
    }
}
