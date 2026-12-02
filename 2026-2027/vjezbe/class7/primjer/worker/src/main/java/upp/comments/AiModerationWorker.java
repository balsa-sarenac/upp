package upp.comments;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.camunda.client.annotation.JobWorker;
import io.camunda.client.annotation.Variable;
import io.camunda.client.exception.CamundaError;
import java.io.IOException;
import java.util.Map;
import java.util.Set;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

@Component
public class AiModerationWorker {

    private static final Logger LOG = LoggerFactory.getLogger(AiModerationWorker.class);
    private static final Set<String> VALID_SEVERITIES = Set.of("none", "low", "high");

    private final LlmClient llmClient;
    private final ObjectMapper mapper = new ObjectMapper();

    public AiModerationWorker(LlmClient llmClient) {
        this.llmClient = llmClient;
    }

    @JobWorker(type = "ai-classify")
    public Map<String, Object> classify(@Variable String text) throws IOException, InterruptedException {
        String raw = llmClient.classify(text);
        ModerationResult result;
        try {
            result = mapper.readValue(raw, ModerationResult.class);
        } catch (JsonProcessingException e) {
            throw CamundaError.bpmnError("AI_INVALID_OUTPUT", "Model did not return valid JSON");
        }
        // TODO (exercise): validate result before returning it to the process:
        // 1. severity must be in VALID_SEVERITIES
        // 2. confidence must be between 0.0 and 1.0 (inclusive)
        // 3. reason must be non-null and non-blank
        // If any check fails, throw CamundaError.bpmnError("AI_INVALID_OUTPUT", "...").
        LOG.info("AI moderation: severity={}, confidence={}, reason={}",
                result.severity(), result.confidence(), result.reason());
        return Map.of(
                "severity", result.severity(),
                "confidence", result.confidence(),
                "reason", result.reason());
    }
}
