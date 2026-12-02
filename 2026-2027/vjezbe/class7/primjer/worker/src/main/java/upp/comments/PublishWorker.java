package upp.comments;

import io.camunda.client.annotation.JobWorker;
import io.camunda.client.annotation.Variable;
import io.camunda.client.exception.CamundaError;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

@Component
public class PublishWorker {

    private static final Logger LOG = LoggerFactory.getLogger(PublishWorker.class);
    private static final Set<String> BLOCKED_AUTHORS = Set.of(
            "Petar Petrovic", "Petar Petrović", "Петар Петровић");

    @JobWorker(type = "publish-comment")
    public Map<String, Object> publish(
            @Variable String text,
            @Variable String firstName,
            @Variable String lastName) {
        String author = (firstName + " " + lastName).trim();
        if (BLOCKED_AUTHORS.contains(author)) {
            throw CamundaError.bpmnError("AUTHOR_BLOCKED", "Author is blocked: " + author);
        }
        if (text.contains("http://") || text.contains("https://")) {
            throw CamundaError.bpmnError("LINK", "Comment contains a link");
        }
        String url = "https://example.com/comments/" + UUID.randomUUID();
        List<String> followers = List.of("ana@example.com", "marko@example.com", "jovana@example.com");
        LOG.info("Published comment by {}: {}", author, url);
        return Map.of("url", url, "followers", followers);
    }
}
