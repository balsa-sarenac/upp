package upp.comments;

import io.camunda.client.annotation.JobWorker;
import io.camunda.client.annotation.Variable;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

@Component
public class ReminderWorker {

    private static final Logger LOG = LoggerFactory.getLogger(ReminderWorker.class);

    @JobWorker(type = "send-reminder")
    public void sendReminder(@Variable String group, @Variable String text) {
        LOG.info("Reminder for {}: comment \"{}\" is waiting", group, text);
    }
}
