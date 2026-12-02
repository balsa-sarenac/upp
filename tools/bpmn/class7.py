"""Generate the executable class 7 models (AI worker + validation fallback + DMN Business Rule Task)."""
from pathlib import Path
import json
import class5
import class6
from class5 import el, q, gate, MAIN, LOW
from class6 import Model6

OUT = Path(__file__).resolve().parents[2] / '2026-2027/vjezbe/class7/bpmn-class7'


class Model7(Model6):
    def business_rule_task(self, id, name, cx, cy, decision_id, result_variable):
        task = self.node(id, 'businessRuleTask', name, cx, cy)
        ext = el(task, 'bpmn:extensionElements')
        el(ext, 'zeebe:calledDecision', decisionId=decision_id, resultVariable=result_variable)
        return task

    def flow(self, a, b, name='', points=None, condition=None, label_at=None, parent=None):
        seq = super().flow(a, b, name, points, condition, label_at, parent)
        if name and len(name) > 2:
            edge = self.plane.find(f"*[@bpmnElement='{seq.get('id')}']")
            bounds = edge.find(f"{q('bpmndi:BPMNLabel')}/{q('dc:Bounds')}")
            if bounds is not None:
                bounds.set('width', str(max(60, len(name) * 11)))
        return seq

    def default_flow(self, a, b, name='', points=None, label_at=None):
        seq = self.flow(a, b, name=name, points=points, label_at=label_at)
        self.nodes[a][0].set('default', seq.get('id'))
        return seq


def build_main(name, title, with_dmn):
    """without DMN: starter/demo (AI worker + fallback); with_dmn: full task solution."""
    m = Model7(name, title)
    m.node('Start', 'startEvent', '', 60, MAIN)
    m.user_task('Submit', 'Унос коментара', 190, MAIN, 'submit-comment', 'kupci')
    m.flow('Start', 'Submit')

    m.service_task('AiClassify', 'AI класификација', 400, MAIN, 'ai-classify',
                   inputs=[('=comment', 'text')],
                   outputs=[('=severity', 'severity'), ('=confidence', 'confidence'), ('=reason', 'reason')])
    m.flow('Submit', 'AiClassify')
    m.boundary_error('AiInvalid', 'Неисправан AI излаз', 'AiClassify', 'AI_INVALID_OUTPUT',
                     'Invalid AI output', side='bottom', label_at=(422, MAIN + 54))

    if not with_dmn:
        gx = 580
        m.node('HighRisk', 'exclusiveGateway', 'Висок ризик?', gx, MAIN, label_at=(460, 128))
        m.flow('AiClassify', 'HighRisk')
        m.node('EndAuto', 'endEvent', 'Одбијен аутоматски', gx, 70, label_at=(gx + 26, 54))
        m.flow('HighRisk', 'EndAuto', 'да', points=[(gx, 175), (gx, 88)],
               condition=gate('severity = "high"'))

        rx = 720
        m.node('ToReview', 'exclusiveGateway', '', rx, MAIN)
        m.default_flow('HighRisk', 'ToReview', 'не')
        m.flow('AiInvalid', 'ToReview', points=[(400, MAIN + 58), (400, LOW), (rx, LOW), (rx, MAIN + 25)])
        px = 880
    else:
        m.business_rule_task('Policy', 'Политика модерисања', 610, MAIN, 'moderation-policy', 'action')
        m.flow('AiClassify', 'Policy')
        gx = 780
        m.node('PolicyGate', 'exclusiveGateway', 'Одлука политике?', gx, MAIN, label_at=(655, 118))
        m.flow('Policy', 'PolicyGate')
        m.node('EndAuto', 'endEvent', 'Одбијен аутоматски', gx, 315, label_at=(gx + 26, 298))
        m.flow('PolicyGate', 'EndAuto', 'одбиј', points=[(gx, MAIN + 25), (gx, 297)],
               condition=gate('action = "auto_reject"'), label_at=(gx + 8, 252))

        rx = 940
        m.node('ToReview', 'exclusiveGateway', '', rx, MAIN)
        m.default_flow('PolicyGate', 'ToReview', 'преглед', label_at=(830, 176))
        m.flow('AiInvalid', 'ToReview',
               points=[(400, MAIN + 58), (400, 410), (rx, 410), (rx, MAIN + 25)])
        px = 1100

    m.user_task('Review', 'Преглед коментара', px, MAIN, 'review-comment', 'zaposleni')
    m.flow('ToReview', 'Review')

    m.node('Approved', 'exclusiveGateway', 'Прихваћен?', px + 165, MAIN)
    m.flow('Review', 'Approved')

    m.user_task('FinalDecision', 'Коначна одлука', px + 315, LOW, 'final-decision', 'administratori')
    m.flow('Approved', 'FinalDecision', 'не',
           points=[(px + 165, MAIN + 25), (px + 165, LOW), (px + 235, LOW)],
           condition=gate('decision = "rejected"'))

    m.node('FinalApproved', 'exclusiveGateway', 'Прихваћен?', px + 480, LOW)
    m.flow('FinalDecision', 'FinalApproved')
    m.node('EndRejected', 'endEvent', 'Одбијен', px + 480, LOW + 115)
    m.flow('FinalApproved', 'EndRejected', 'не',
           points=[(px + 480, LOW + 25), (px + 480, LOW + 97)],
           condition=gate('finalDecision = "rejected"'))

    mx = px + 590
    m.node('Merge', 'exclusiveGateway', '', mx, MAIN)
    m.default_flow('Approved', 'Merge', 'да')
    m.default_flow('FinalApproved', 'Merge', 'да',
                   points=[(px + 505, LOW), (mx, LOW), (mx, MAIN + 25)])
    if with_dmn:
        m.flow('PolicyGate', 'Merge', 'одобри',
               points=[(gx, MAIN - 25), (gx, 70), (mx, 70), (mx, MAIN - 25)],
               condition=gate('action = "auto_approve"'),
               label_at=(gx + 12, 48))

    m.call_activity('Publish', 'Објава коментара', mx + 160, MAIN, 'publish-comment',
                    inputs=[('=comment', 'comment'), ('=firstName', 'firstName'), ('=lastName', 'lastName')],
                    outputs=[('=url', 'url'), ('=followers', 'followers')])
    m.flow('Merge', 'Publish')

    m.node('Published', 'exclusiveGateway', 'Објављен?', mx + 320, MAIN)
    m.flow('Publish', 'Published')
    m.node('EndNotPublished', 'endEvent', 'Није објављен', mx + 320, LOW)
    m.default_flow('Published', 'EndNotPublished', 'не',
                   points=[(mx + 320, MAIN + 25), (mx + 320, LOW - 18)])

    m.service_task('Notify', 'Обавјештење пратиоцу', mx + 510, MAIN, 'send-notification')
    m.multi_instance('Notify', '=followers', 'follower')
    m.flow('Published', 'Notify', 'да', condition=gate('url != null'))

    m.node('EndPublished', 'endEvent', 'Објављен', mx + 670, MAIN)
    m.flow('Notify', 'EndPublished')
    m.save()


def build_dmn_excerpt():
    """Zoomed-in view of AI classification + DMN policy + 3-way routing for clear slide projection."""
    m = Model7('02-komentari-ai-dmn-dio', 'Рјешење: AI класификација, DMN политика и рутирање',
               'comment-review-ai-excerpt', 'AI и DMN дио')
    m.node('Start', 'startEvent', '', 60, MAIN)
    m.user_task('Submit', 'Унос коментара', 190, MAIN, 'submit-comment', 'kupci')
    m.flow('Start', 'Submit')

    m.service_task('AiClassify', 'AI класификација', 400, MAIN, 'ai-classify',
                   inputs=[('=comment', 'text')],
                   outputs=[('=severity', 'severity'), ('=confidence', 'confidence'), ('=reason', 'reason')])
    m.flow('Submit', 'AiClassify')
    m.boundary_error('AiInvalid', 'Неисправан AI излаз', 'AiClassify', 'AI_INVALID_OUTPUT',
                     'Invalid AI output', side='bottom', label_at=(422, MAIN + 54))

    m.business_rule_task('Policy', 'Политика модерисања', 610, MAIN, 'moderation-policy', 'action')
    m.flow('AiClassify', 'Policy')

    gx = 780
    m.node('PolicyGate', 'exclusiveGateway', 'Одлука политике?', gx, MAIN, label_at=(655, 118))
    m.flow('Policy', 'PolicyGate')

    m.node('EndAuto', 'endEvent', 'Одбијен аутоматски', gx, 315, label_at=(gx + 26, 298))
    m.flow('PolicyGate', 'EndAuto', 'одбиј', points=[(gx, MAIN + 25), (gx, 297)],
           condition=gate('action = "auto_reject"'), label_at=(gx + 8, 252))

    rx = 940
    m.node('ToReview', 'exclusiveGateway', '', rx, MAIN)
    m.default_flow('PolicyGate', 'ToReview', 'преглед', label_at=(830, 176))
    m.flow('AiInvalid', 'ToReview', points=[(400, MAIN + 58), (400, 410), (rx, 410), (rx, MAIN + 25)])

    m.user_task('Review', 'Преглед коментара', 1110, MAIN, 'review-comment', 'zaposleni')
    m.flow('ToReview', 'Review')

    m.call_activity('Publish', 'Објава коментара', 1110, 70, 'publish-comment',
                    inputs=[('=comment', 'comment'), ('=firstName', 'firstName'), ('=lastName', 'lastName')],
                    outputs=[('=url', 'url'), ('=followers', 'followers')])
    m.flow('PolicyGate', 'Publish', 'одобри',
           points=[(gx, MAIN - 25), (gx, 70), (1030, 70)],
           condition=gate('action = "auto_approve"'),
           label_at=(gx + 14, 48))
    m.save()


if __name__ == '__main__':
    class5.OUT = OUT
    class5.manifest = []
    OUT.mkdir(parents=True, exist_ok=True)
    class6.publish_process()
    build_main('01-komentari-ai', 'Коментари: AI класификација и fallback на човјека', False)
    build_main('02-komentari-ai-dmn', 'Рјешење: AI + DMN политика модерисања', True)
    build_dmn_excerpt()
    (OUT / 'manifest.json').write_text(json.dumps(class5.manifest, ensure_ascii=False, indent=2) + '\n',
                                       encoding='utf-8')
