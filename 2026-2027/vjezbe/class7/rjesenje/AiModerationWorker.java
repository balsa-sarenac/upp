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
        if (result.severity() == null || !VALID_SEVERITIES.contains(result.severity())) {
            throw CamundaError.bpmnError("AI_INVALID_OUTPUT", "Invalid severity: " + result.severity());
        }
        if (result.confidence() < 0.0 || result.confidence() > 1.0) {
            throw CamundaError.bpmnError("AI_INVALID_OUTPUT", "Confidence out of range: " + result.confidence());
        }
        if (result.reason() == null || result.reason().isBlank()) {
            throw CamundaError.bpmnError("AI_INVALID_OUTPUT", "Missing moderation reason");
        }
        LOG.info("AI moderation: severity={}, confidence={}, reason={}",
                result.severity(), result.confidence(), result.reason());
        return Map.of(
                "severity", result.severity(),
                "confidence", result.confidence(),
                "reason", result.reason());
    }
}
