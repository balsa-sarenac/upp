"""Generate the executable class 6 models (Call Activity, Multi-Instance, Event Subprocess)."""
from contextlib import contextmanager
from pathlib import Path
import json
import class5
from class5 import Model, el, q, gate, MAIN, LOW, PRIORITY_EXPR

OUT = Path(__file__).resolve().parents[2] / '2026-2027/vjezbe/class6/bpmn-class6'


class Model6(Model):
    @contextmanager
    def inside(self, parent):
        process, self.process = self.process, parent if parent is not None else self.process
        try:
            yield
        finally:
            self.process = process

    def node(self, id, kind, name, cx, cy, parent=None, **attrs):
        with self.inside(parent):
            return super().node(id, kind, name, cx, cy, **attrs)

    def flow(self, a, b, name='', points=None, condition=None, label_at=None, parent=None):
        with self.inside(parent):
            return super().flow(a, b, name, points, condition, label_at)

    def event_subprocess(self, id, name, x, y, w, h):
        sub = self.node(id, 'subProcess', name, 0, 0, triggeredByEvent='true')
        shape = self.plane.find(f"*[@bpmnElement='{id}']")
        shape.set('isExpanded', 'true')
        bounds = shape.find(q('dc:Bounds'))
        for k, v in (('x', x), ('y', y), ('width', w), ('height', h)):
            bounds.set(k, str(v))
        return sub

    def message_start(self, id, name, cx, cy, message, parent, interrupting=True):
        attrs = {} if interrupting else {'isInterrupting': 'false'}
        start = self.node(id, 'startEvent', name, cx, cy, parent=parent, **attrs)
        el(start, 'bpmn:messageEventDefinition', messageRef=message)
        return start

    def message(self, id, name, key):
        msg = el(self.root, 'bpmn:message', id=id, name=name)
        el(el(msg, 'bpmn:extensionElements'), 'zeebe:subscription', correlationKey=key)
        self.root.remove(msg)
        self.root.insert(0, msg)
        return id

    def call_activity(self, id, name, cx, cy, process_id, inputs=(), outputs=()):
        task = self.node(id, 'callActivity', name, cx, cy)
        ext = el(task, 'bpmn:extensionElements')
        el(ext, 'zeebe:calledElement', processId=process_id, propagateAllChildVariables='false')
        io = el(ext, 'zeebe:ioMapping')
        for source, target in inputs:
            el(io, 'zeebe:input', source=source, target=target)
        for source, target in outputs:
            el(io, 'zeebe:output', source=source, target=target)
        return task

    def save(self):
        # Child elements of an expanded subprocess need the same ordering as top-level ones.
        for sub in self.process.iter(q('bpmn:subProcess')):
            for obj in sub:
                refs = ([c for c in obj if c.tag == q('bpmn:incoming')]
                        + [c for c in obj if c.tag == q('bpmn:outgoing')])
                ext = [c for c in obj if c.tag == q('bpmn:extensionElements')]
                rest = [c for c in obj if c not in refs and c not in ext]
                for c in list(obj):
                    obj.remove(c)
                obj.extend(ext + refs + rest)
        super().save()


def main_process(name, title, with_mi):
    """Main comment review calling publish-comment; with_mi adds Multi-Instance notifications."""
    m = Model6(name, title)
    m.node('Start', 'startEvent', '', 60, MAIN)
    m.user_task('Submit', 'Унос коментара', 190, MAIN, 'submit-comment', 'kupci')
    m.script_task('Priority', 'Приоритет', 400, MAIN, PRIORITY_EXPR, 'priority')
    m.service_task('WordCheck', 'Провјера ријечи', 610, MAIN, 'word-check',
                   inputs=[('=comment', 'text')],
                   outputs=[('=banned', 'hasBannedWords')])
    m.node('Banned', 'exclusiveGateway', 'Забрањене ријечи?', 780, MAIN, label_at=(655, 122))
    m.node('EndAuto', 'endEvent', 'Одбијен аутоматски', 780, 70, label_at=(806, 56))
    m.flow('Start', 'Submit')
    m.flow('Submit', 'Priority')
    m.flow('Priority', 'WordCheck')
    m.flow('WordCheck', 'Banned')
    m.flow('Banned', 'EndAuto', 'да', points=[(780, 175), (780, 88)], condition=gate('hasBannedWords'))

    x = 960
    m.user_task('Review', 'Преглед коментара', x, MAIN, 'review-comment', 'zaposleni')
    m.flow('Banned', 'Review', 'не', condition=gate('not(hasBannedWords)'))

    m.boundary_timer('Deadline', '2 дана', 'Review', 'P2D', dx=40, label_at=(x + 56, MAIN + 56))
    m.boundary_timer('Remind', '1 дан', 'Review', 'P1D', interrupting=False, dx=-40,
                     label_at=(x - 160, MAIN + 54))
    m.service_task('Reminder', 'Подсјетник запосленом', x - 40, LOW + 130, 'send-reminder',
                   inputs=[('="zaposleni"', 'group'), ('=comment', 'text')])
    m.flow('Remind', 'Reminder', points=[(x - 40, MAIN + 58), (x - 40, LOW + 90)])
    m.node('EndReminder', 'endEvent', 'Подсјетник послат', x + 130, LOW + 130)
    m.flow('Reminder', 'EndReminder')

    m.node('Approved', 'exclusiveGateway', 'Прихваћен?', x + 170, MAIN)
    m.flow('Review', 'Approved')
    m.node('ToAdmin', 'exclusiveGateway', '', x + 170, LOW)
    m.flow('Approved', 'ToAdmin', 'не', points=[(x + 170, MAIN + 25), (x + 170, LOW - 25)],
           condition=gate('decision = "rejected"'))
    m.flow('Deadline', 'ToAdmin', points=[(x + 40, MAIN + 58), (x + 40, LOW), (x + 145, LOW)])

    m.user_task('FinalDecision', 'Коначна одлука', x + 320, LOW, 'final-decision', 'administratori')
    m.flow('ToAdmin', 'FinalDecision')
    m.node('FinalApproved', 'exclusiveGateway', 'Прихваћен?', x + 490, LOW)
    m.flow('FinalDecision', 'FinalApproved')
    m.node('EndRejected', 'endEvent', 'Одбијен', x + 490, LOW + 120)
    m.flow('FinalApproved', 'EndRejected', 'не', points=[(x + 490, LOW + 25), (x + 490, LOW + 102)],
           condition=gate('finalDecision = "rejected"'))

    m.node('Merge', 'exclusiveGateway', '', x + 600, MAIN)
    m.flow('Approved', 'Merge', 'да', condition=gate('decision = "approved"'))
    m.flow('FinalApproved', 'Merge', 'да', points=[(x + 515, LOW), (x + 600, LOW), (x + 600, MAIN + 25)],
           condition=gate('finalDecision = "approved"'))

    m.call_activity('Publish', 'Објава коментара', x + 760, MAIN, 'publish-comment',
                    inputs=[('=comment', 'comment'), ('=firstName', 'firstName'), ('=lastName', 'lastName')],
                    outputs=[('=url', 'url'), ('=followers', 'followers')])
    m.flow('Merge', 'Publish')

    m.node('Published', 'exclusiveGateway', 'Објављен?', x + 920, MAIN)
    m.flow('Publish', 'Published')
    m.node('EndNotPublished', 'endEvent', 'Није објављен', x + 920, LOW)
    m.flow('Published', 'EndNotPublished', 'не', points=[(x + 920, MAIN + 25), (x + 920, LOW - 18)],
           condition=gate('url = null'))

    if with_mi:
        m.service_task('Notify', 'Обавјештење пратиоцу', x + 1110, MAIN, 'send-notification')
        m.multi_instance('Notify', '=followers', 'follower')
        m.flow('Published', 'Notify', 'да', condition=gate('url != null'))
        m.node('EndPublished', 'endEvent', 'Објављен', x + 1270, MAIN)
        m.flow('Notify', 'EndPublished')
    else:
        m.node('EndPublished', 'endEvent', 'Објављен', x + 1070, MAIN)
        m.flow('Published', 'EndPublished', 'да', condition=gate('url != null'))
    m.save()


def publish_process():
    """Called process publish-comment: extracted from Class 5's publish + link-removal section."""
    m = Model6('05-objava-komentara', 'Позвани процес: објава коментара',
               'publish-comment', 'Објава коментара')
    m.node('Start', 'startEvent', '', 60, MAIN)
    m.node('Retry', 'exclusiveGateway', '', 160, MAIN)
    m.flow('Start', 'Retry')

    ox = 330
    m.service_task('Publish', 'Објава на сајту', ox, MAIN, 'publish-comment',
                   inputs=[('=comment', 'text')],
                   outputs=[('=url', 'url'), ('=followers', 'followers')])
    m.flow('Retry', 'Publish')

    m.boundary_error('Blocked', 'Аутор блокиран', 'Publish', 'AUTHOR_BLOCKED', 'Author blocked',
                     side='top', label_at=(ox + 22, MAIN - 84))
    m.node('EndBlocked', 'endEvent', 'Блокиран аутор', ox, 70, label_at=(ox + 26, 54))
    m.flow('Blocked', 'EndBlocked', points=[(ox, MAIN - 58), (ox, 88)])

    m.boundary_error('Link', 'Има линк', 'Publish', 'LINK', 'Comment contains a link',
                     side='bottom', label_at=(ox + 22, MAIN + 54))
    uy = 350
    m.user_task('RemoveLink', 'Уклањање линка', ox, uy, 'remove-link', 'administratori')
    m.flow('Link', 'RemoveLink', points=[(ox, MAIN + 58), (ox, uy - 40)])
    m.flow('RemoveLink', 'Retry', points=[(ox - 80, uy), (160, uy), (160, MAIN + 25)])

    m.boundary_timer('Deadline', '1 дан', 'RemoveLink', 'P1D', dx=45, label_at=(ox + 66, uy + 52))
    m.node('EndNotPublished', 'endEvent', 'Није објављен', ox + 160, uy + 100)
    m.flow('Deadline', 'EndNotPublished',
           points=[(ox + 45, uy + 58), (ox + 45, uy + 100), (ox + 142, uy + 100)])

    m.boundary_timer('Remind', '12 сати', 'RemoveLink', 'PT12H', interrupting=False, dx=-45,
                     label_at=(ox - 165, uy + 52))
    m.service_task('Reminder', 'Подсјетник администратору', ox - 45, uy + 185, 'send-reminder',
                   inputs=[('="administratori"', 'group'), ('=comment', 'text')])
    m.flow('Remind', 'Reminder', points=[(ox - 45, uy + 58), (ox - 45, uy + 145)])
    m.node('EndReminder', 'endEvent', 'Подсјетник послат', ox + 160, uy + 185)
    m.flow('Reminder', 'EndReminder')

    m.node('End', 'endEvent', 'Објављен', ox + 180, MAIN)
    m.flow('Publish', 'End')
    m.save()


def mi_excerpt():
    """Zoomed-in view of Call Activity + outcome + Multi-Instance for clear projection on slides."""
    m = Model6('07-komentari-mi-dio', 'Рјешење: позив објаве и обавјештења',
               'comment-review-mi-excerpt', 'Позив и обавјештења')
    m.node('Start', 'startEvent', 'Прихваћен', 60, MAIN)
    m.call_activity('Publish', 'Објава коментара', 220, MAIN, 'publish-comment',
                    inputs=[('=comment', 'comment'), ('=firstName', 'firstName'), ('=lastName', 'lastName')],
                    outputs=[('=url', 'url'), ('=followers', 'followers')])
    m.flow('Start', 'Publish')
    m.node('Published', 'exclusiveGateway', 'Објављен?', 380, MAIN)
    m.flow('Publish', 'Published')
    m.node('EndNotPublished', 'endEvent', 'Није објављен', 380, LOW)
    m.flow('Published', 'EndNotPublished', 'не', points=[(380, MAIN + 25), (380, LOW - 18)],
           condition=gate('url = null'))
    m.service_task('Notify', 'Обавјештење пратиоцу', 560, MAIN, 'send-notification')
    m.multi_instance('Notify', '=followers', 'follower')
    m.flow('Published', 'Notify', 'да', condition=gate('url != null'))
    m.node('EndPublished', 'endEvent', 'Објављен', 720, MAIN)
    m.flow('Notify', 'EndPublished')
    m.save()


def withdraw_example():
    m = Model6('06-povlacenje', 'Само примјер: повлачење и допуна коментара', 'comment-withdrawal',
               'Коментар са повлачењем и допуном')
    m.message('Withdrawn', 'comment-withdrawn', '=commentId')
    m.message('Amended', 'comment-amended', '=commentId')
    m.node('Start', 'startEvent', '', 160, 100)
    m.user_task('Submit', 'Унос коментара', 300, 100, 'submit-comment', 'kupci')
    m.user_task('Review', 'Преглед коментара', 520, 100, 'review-comment', 'zaposleni')
    m.node('End', 'endEvent', 'Прегледан', 690, 100)
    m.flow('Start', 'Submit')
    m.flow('Submit', 'Review')
    m.flow('Review', 'End')

    withdraw = m.event_subprocess('Withdrawal', 'Повлачење (прекида процес)', 20, 200, 450, 160)
    m.message_start('WithdrawStart', 'Аутор повукао коментар', 90, 280, 'Withdrawn', withdraw)
    with m.inside(withdraw):
        m.service_task('NotifyWithdrawn', 'Обавјештење рецензенту', 240, 280, 'notify-withdrawal',
                       inputs=[('=commentId', 'commentId')])
    m.node('WithdrawEnd', 'endEvent', 'Повучен', 410, 280, parent=withdraw)
    m.flow('WithdrawStart', 'NotifyWithdrawn', parent=withdraw)
    m.flow('NotifyWithdrawn', 'WithdrawEnd', parent=withdraw)

    amend = m.event_subprocess('Amendment', 'Допуна (не прекида процес)', 510, 200, 450, 160)
    m.message_start('AmendStart', 'Аутор допунио коментар', 580, 280, 'Amended', amend,
                    interrupting=False)
    with m.inside(amend):
        m.service_task('AddAmendment', 'Додавање допуне', 730, 280, 'add-amendment')
    m.node('AmendEnd', 'endEvent', 'Допуњен', 900, 280, parent=amend)
    m.flow('AmendStart', 'AddAmendment', parent=amend)
    m.flow('AddAmendment', 'AmendEnd', parent=amend)
    m.save()


if __name__ == '__main__':
    class5.OUT = OUT
    class5.manifest = []
    OUT.mkdir(parents=True, exist_ok=True)
    main_process('04-komentari-poziv', 'Коментари: позив процеса објаве', False)
    publish_process()
    withdraw_example()
    main_process('07-komentari-mi', 'Рјешење: позив објаве и multi-instance обавјештења', True)
    mi_excerpt()
    (OUT / 'manifest.json').write_text(json.dumps(class5.manifest, ensure_ascii=False, indent=2) + '\n',
                                       encoding='utf-8')
