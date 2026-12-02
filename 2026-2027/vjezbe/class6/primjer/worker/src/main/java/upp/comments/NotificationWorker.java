package upp.comments;

import io.camunda.client.annotation.JobWorker;
import io.camunda.client.annotation.Variable;
import java.nio.file.Files;
import java.nio.file.Path;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

@Component
public class NotificationWorker {

    private static final Logger LOG = LoggerFactory.getLogger(NotificationWorker.class);
    private static final Path FAILURE_FLAG = Path.of("smtp-failure.txt").toAbsolutePath();

    // TODO (exercise): add @JobWorker(type = "send-notification") for this method.
    public void notifyFollower(@Variable String follower, @Variable String url) {
        if (follower.startsWith("marko") && Files.exists(FAILURE_FLAG)) {
            throw new IllegalStateException("SMTP delivery failed for " + follower + " (" + FAILURE_FLAG + ")");
        }
        LOG.info("Notifying {}: new comment at {}", follower, url);
    }
}
