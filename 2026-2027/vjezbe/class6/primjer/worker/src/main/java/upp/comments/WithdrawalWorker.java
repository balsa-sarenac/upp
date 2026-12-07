package upp.comments;

import io.camunda.client.annotation.JobWorker;
import io.camunda.client.annotation.Variable;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

@Component
public class WithdrawalWorker {

    private static final Logger LOG = LoggerFactory.getLogger(WithdrawalWorker.class);

    @JobWorker(type = "notify-withdrawal")
    public void notifyWithdrawal(@Variable String commentId) {
        LOG.info("Comment {} withdrawn, review canceled", commentId);
    }

    @JobWorker(type = "add-amendment")
    public Map<String, Object> addAmendment(@Variable String commentId, @Variable String comment,
            @Variable String amendment) {
        LOG.info("Comment {} amended: {}", commentId, amendment);
        return Map.of("comment", comment + "\n\nДопуна: " + amendment);
    }
}
