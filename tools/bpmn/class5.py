"""Generate the executable class 5 comment-review models; run from any working directory."""
from pathlib import Path
import json
import xml.etree.ElementTree as E

OUT = Path(__file__).resolve().parents[2] / '2026-2027/vjezbe/class5/bpmn-class5'
NS = {'bpmn': 'http://www.omg.org/spec/BPMN/20100524/MODEL',
      'bpmndi': 'http://www.omg.org/spec/BPMN/20100524/DI',
      'dc': 'http://www.omg.org/spec/DD/20100524/DC',
      'di': 'http://www.omg.org/spec/DD/20100524/DI',
      'zeebe': 'http://camunda.org/schema/zeebe/1.0',
      'modeler': 'http://camunda.org/schema/modeler/1.0',
      'xsi': 'http://www.w3.org/2001/XMLSchema-instance'}
for prefix, uri in NS.items():
    E.register_namespace(prefix, uri)

MAIN = 200
LOW = 340


def q(tag):
    prefix, local = tag.split(':')
    return '{' + NS[prefix] + '}' + local


def el(parent, tag, **attrs):
    return E.SubElement(parent, q(tag), {q(k) if ':' in k else k: str(v) for k, v in attrs.items()})


class Model:
    def __init__(self, name, title, process_id='comment-review', process_name='Коментар'):
        self.name, self.title = name, title
        self.root = E.Element(q('bpmn:definitions'), {
            'id': 'Definitions', 'targetNamespace': 'https://upp.example/class5',
            q('modeler:executionPlatform'): 'Camunda Cloud',
            q('modeler:executionPlatformVersion'): '8.10.0'})
        self.errors = {}
        self.process = el(self.root, 'bpmn:process', id=process_id, name=process_name, isExecutable='true')
        diagram = el(self.root, 'bpmndi:BPMNDiagram', id='Diagram')
        self.plane = el(diagram, 'bpmndi:BPMNPlane', id='Plane', bpmnElement=process_id)
        self.nodes = {}
        self.serial = 0

    def node(self, id, kind, name, cx, cy, label_at=None, **attrs):
        w, h = (50, 50) if 'Gateway' in kind else (36, 36) if 'Event' in kind else (160, 80)
        obj = el(self.process, 'bpmn:' + kind, id=id, name=name, **attrs)
        x, y = cx - w / 2, cy - h / 2
        self.nodes[id] = (obj, cx, cy, w, h)
        shape = el(self.plane, 'bpmndi:BPMNShape', id=id + '_di', bpmnElement=id)
        if kind == 'exclusiveGateway':
            shape.set('isMarkerVisible', 'true')
        el(shape, 'dc:Bounds', x=x, y=y, width=w, height=h)
        if name and ('Event' in kind or 'Gateway' in kind):
            label = el(shape, 'bpmndi:BPMNLabel')
            if label_at:
                el(label, 'dc:Bounds', x=label_at[0], y=label_at[1], width=120, height=34)
            elif 'Gateway' in kind:
                el(label, 'dc:Bounds', x=cx - 60, y=cy - 62, width=120, height=30)
            else:
                el(label, 'dc:Bounds', x=cx - 55, y=cy + 22, width=110, height=40)
        return obj

    def user_task(self, id, name, cx, cy, form, group):
        task = self.node(id, 'userTask', name, cx, cy)
        ext = el(task, 'bpmn:extensionElements')
        el(ext, 'zeebe:userTask')
        el(ext, 'zeebe:formDefinition', formId=form)
        el(ext, 'zeebe:assignmentDefinition', candidateGroups=group)
        return task

    def service_task(self, id, name, cx, cy, type, inputs=(), outputs=()):
        task = self.node(id, 'serviceTask', name, cx, cy)
        ext = el(task, 'bpmn:extensionElements')
        el(ext, 'zeebe:taskDefinition', type=type, retries=3)
        if inputs or outputs:
            io = el(ext, 'zeebe:ioMapping')
            for source, target in inputs:
                el(io, 'zeebe:input', source=source, target=target)
            for source, target in outputs:
                el(io, 'zeebe:output', source=source, target=target)
        return task

    def script_task(self, id, name, cx, cy, expression, result_variable):
        task = self.node(id, 'scriptTask', name, cx, cy)
        ext = el(task, 'bpmn:extensionElements')
        el(ext, 'zeebe:script', expression=expression, resultVariable=result_variable)
        return task

    def error(self, code, name):
        if code not in self.errors:
            self.errors[code] = el(self.root, 'bpmn:error', id='Error_' + code, name=name, errorCode=code)
            # BPMN requires root elements before the process.
            self.root.remove(self.errors[code])
            self.root.insert(0, self.errors[code])
        return 'Error_' + code

    def boundary_error(self, id, name, task, code, error_name, side='bottom', dx=0, label_at=None):
        _, cx, cy, w, h = self.nodes[task]
        by = cy - h / 2 if side == 'top' else cy + h / 2
        default_label = (cx + dx + 22, by - 34) if side == 'top' else (cx + dx + 22, by + 14)
        event = self.node(id, 'boundaryEvent', name, cx + dx, by, attachedToRef=task,
                          label_at=label_at or default_label)
        el(event, 'bpmn:errorEventDefinition', errorRef=self.error(code, error_name))
        return event

    def boundary_timer(self, id, name, task, duration, interrupting=True, dx=0, label_at=None):
        _, cx, cy, w, h = self.nodes[task]
        attrs = {} if interrupting else {'cancelActivity': 'false'}
        event = self.node(id, 'boundaryEvent', name, cx + dx, cy + h / 2, attachedToRef=task,
                          label_at=label_at or (cx + dx + 20, cy + h / 2 + 16), **attrs)
        timer = el(event, 'bpmn:timerEventDefinition')
        el(timer, 'bpmn:timeDuration', **{'xsi:type': 'bpmn:tFormalExpression'}).text = duration
        return event

    def multi_instance(self, task, collection, element):
        obj = self.nodes[task][0]
        mi = el(obj, 'bpmn:multiInstanceLoopCharacteristics')
        el(el(mi, 'bpmn:extensionElements'), 'zeebe:loopCharacteristics',
           inputCollection=collection, inputElement=element)

    def flow(self, a, b, name='', points=None, condition=None, label_at=None):
        self.serial += 1
        id = 'Flow_' + str(self.serial)
        A, ax, ay, aw, ah = self.nodes[a]
        B, bx, by, bw, bh = self.nodes[b]
        obj = el(self.process, 'bpmn:sequenceFlow', id=id, sourceRef=a, targetRef=b, name=name)
        if condition:
            cond = el(obj, 'bpmn:conditionExpression', **{'xsi:type': 'bpmn:tFormalExpression'})
            cond.text = condition
        el(A, 'bpmn:outgoing').text = id
        el(B, 'bpmn:incoming').text = id
        edge = el(self.plane, 'bpmndi:BPMNEdge', id=id + '_di', bpmnElement=id)
        points = points or [(ax + aw / 2, ay), (bx - bw / 2, by)]
        for px, py in points:
            el(edge, 'di:waypoint', x=px, y=py)
        if name:
            label = el(edge, 'bpmndi:BPMNLabel')
            if label_at:
                el(label, 'dc:Bounds', x=label_at[0], y=label_at[1], width=30, height=14)
            else:
                (x1, y1), (x2, y2) = points[0], points[1]
                el(label, 'dc:Bounds', x=(x1 + x2) / 2 + 6, y=(y1 + y2) / 2 - 22, width=30, height=14)
        return obj

    def save(self):
        ids = [n.get('id') for n in self.root.iter() if n.get('id')]
        assert len(ids) == len(set(ids)), self.name
        for obj in self.root.iter():
            for key in ('sourceRef', 'targetRef', 'attachedToRef', 'bpmnElement', 'errorRef'):
                if obj.get(key):
                    assert obj.get(key) in ids, (self.name, key, obj.get(key))
        # Zeebe expects incoming/outgoing before other children of a flow node.
        for obj in self.process:
            refs = ([c for c in obj if c.tag == q('bpmn:incoming')]
                    + [c for c in obj if c.tag == q('bpmn:outgoing')])
            ext = [c for c in obj if c.tag == q('bpmn:extensionElements')]
            rest = [c for c in obj if c not in refs and c not in ext]
            for c in list(obj):
                obj.remove(c)
            obj.extend(ext + refs + rest)
        E.indent(self.root)
        E.ElementTree(self.root).write(OUT / (self.name + '.bpmn'), encoding='utf-8', xml_declaration=True)
        manifest.append({'name': self.name, 'title': self.title, 'fontSize': 16})


def gate(cond):
    return '=' + cond


PRIORITY_EXPR = '=if string length(comment) > 200 then "high" else "normal"'


def build(name, title, stage):
    """stage 0: class 4; 1: script, workers, error; 2: timers on review; 3: full task solution."""
    m = Model(name, title)
    m.node('Start', 'startEvent', '', 60, MAIN)
    m.user_task('Submit', 'Унос коментара', 190, MAIN, 'submit-comment', 'kupci')
    if stage == 0:
        m.flow('Start', 'Submit')
        x = 420
    else:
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
        m.flow('Banned', 'EndAuto', 'да', points=[(780, 175), (780, 88)],
               condition=gate('hasBannedWords'))
        x = 960

    m.user_task('Review', 'Преглед коментара', x, MAIN, 'review-comment', 'zaposleni')
    if stage == 0:
        m.flow('Submit', 'Review')
    else:
        m.flow('Banned', 'Review', 'не', condition=gate('not(hasBannedWords)'))

    m.node('Approved', 'exclusiveGateway', 'Прихваћен?', x + 170, MAIN)
    m.flow('Review', 'Approved')
    m.user_task('FinalDecision', 'Коначна одлука', x + 320, LOW, 'final-decision', 'administratori')
    if stage < 2:
        m.flow('Approved', 'FinalDecision', 'не', points=[(x + 170, MAIN + 25), (x + 170, LOW), (x + 240, LOW)],
               condition=gate('decision = "rejected"'))
    else:
        m.node('ToAdmin', 'exclusiveGateway', '', x + 170, LOW)
        m.flow('Approved', 'ToAdmin', 'не', points=[(x + 170, MAIN + 25), (x + 170, LOW - 25)],
               condition=gate('decision = "rejected"'))
        m.boundary_timer('Deadline', '2 дана', 'Review', 'P2D', dx=40,
                         label_at=(x + 56, MAIN + 56))
        m.flow('Deadline', 'ToAdmin', points=[(x + 40, MAIN + 58), (x + 40, LOW), (x + 145, LOW)])
        m.flow('ToAdmin', 'FinalDecision')
        m.boundary_timer('Remind', '1 дан', 'Review', 'P1D', interrupting=False, dx=-40,
                         label_at=(x - 160, MAIN + 54))
        m.service_task('Reminder', 'Подсјетник запосленом', x - 40, LOW + 130, 'send-reminder',
                       inputs=[('="zaposleni"', 'group'), ('=comment', 'text')])
        m.flow('Remind', 'Reminder', points=[(x - 40, MAIN + 58), (x - 40, LOW + 90)])
        m.node('EndReminder', 'endEvent', 'Подсјетник послат', x + 130, LOW + 130)
        m.flow('Reminder', 'EndReminder')

    m.node('FinalApproved', 'exclusiveGateway', 'Прихваћен?', x + 490, LOW)
    m.flow('FinalDecision', 'FinalApproved')
    m.node('EndRejected', 'endEvent', 'Одбијен', x + 490, LOW + 120)
    m.flow('FinalApproved', 'EndRejected', 'не', points=[(x + 490, LOW + 25), (x + 490, LOW + 102)],
           condition=gate('finalDecision = "rejected"'))

    m.node('Merge', 'exclusiveGateway', '', x + 600, MAIN)
    m.flow('Approved', 'Merge', 'да', condition=gate('decision = "approved"'))
    if stage < 3:
        m.flow('FinalApproved', 'Merge', 'да', points=[(x + 515, LOW), (x + 600, LOW), (x + 600, MAIN + 25)],
               condition=gate('finalDecision = "approved"'))
    else:
        m.flow('FinalApproved', 'Merge', 'да', points=[(x + 515, LOW), (x + 588, LOW), (x + 588, MAIN + 13)],
               condition=gate('finalDecision = "approved"'))

    if stage == 0:
        m.node('EndPublished', 'endEvent', 'Прихваћен', x + 700, MAIN)
        m.flow('Merge', 'EndPublished')
        m.save()
        return

    ox = x + 760
    m.service_task('Publish', 'Објава коментара', ox, MAIN, 'publish-comment',
                   inputs=[('=comment', 'text')],
                   outputs=[('=url', 'url')])
    m.flow('Merge', 'Publish')

    if stage < 3:
        m.boundary_error('Blocked', 'Аутор блокиран', 'Publish', 'AUTHOR_BLOCKED', 'Author blocked',
                         side='bottom', label_at=(ox + 22, MAIN + 56))
        m.node('EndBlocked', 'endEvent', 'Одбијен: блокиран аутор', ox, LOW + 20)
        m.flow('Blocked', 'EndBlocked', points=[(ox, MAIN + 58), (ox, LOW + 2)])
    else:
        m.boundary_error('Blocked', 'Аутор блокиран', 'Publish', 'AUTHOR_BLOCKED', 'Author blocked',
                         side='top', label_at=(ox + 22, MAIN - 84))
        m.node('EndBlocked', 'endEvent', 'Одбијен: блокиран аутор', ox, 70, label_at=(ox + 26, 54))
        m.flow('Blocked', 'EndBlocked', points=[(ox, MAIN - 58), (ox, 88)])

        m.boundary_error('Link', 'Има линк', 'Publish', 'LINK', 'Comment contains a link',
                         side='bottom', label_at=(ox + 22, MAIN + 54))
        uy = LOW + 40
        m.user_task('RemoveLink', 'Уклањање линка', ox, uy, 'remove-link', 'administratori')
        m.flow('Link', 'RemoveLink', points=[(ox, MAIN + 58), (ox, uy - 40)])
        m.flow('RemoveLink', 'Merge',
               points=[(ox - 80, uy), (x + 612, uy), (x + 612, MAIN + 13)])

        m.boundary_timer('LinkDeadline', '1 дан', 'RemoveLink', 'P1D', dx=45,
                         label_at=(ox + 66, uy + 52))
        m.node('EndNotPublished', 'endEvent', 'Није објављен', ox + 130, uy + 115)
        m.flow('LinkDeadline', 'EndNotPublished',
               points=[(ox + 45, uy + 58), (ox + 45, uy + 115), (ox + 112, uy + 115)])

        m.boundary_timer('LinkRemind', '12 сати', 'RemoveLink', 'PT12H', interrupting=False, dx=-45,
                         label_at=(ox - 165, uy + 52))
        m.service_task('LinkReminder', 'Подсјетник администратору', ox - 45, uy + 200, 'send-reminder',
                       inputs=[('="administratori"', 'group'), ('=comment', 'text')])
        m.flow('LinkRemind', 'LinkReminder', points=[(ox - 45, uy + 58), (ox - 45, uy + 160)])
        m.node('EndLinkReminder', 'endEvent', 'Подсјетник послат', ox + 130, uy + 200)
        m.flow('LinkReminder', 'EndLinkReminder')

    m.node('EndPublished', 'endEvent', 'Објављен', ox + 170, MAIN)
    m.flow('Publish', 'EndPublished')
    m.save()


def build_link_excerpt():
    """Zoomed-in view of the publishing + link-removal section for clear projection on slides."""
    m = Model('04-komentari-link-dio', 'Рјешење: дио за објаву и уклањање линка',
              process_id='comment-review-excerpt', process_name='Дио за објаву')
    m.node('Start', 'startEvent', 'Прихваћен', 60, MAIN)
    m.node('Merge', 'exclusiveGateway', '', 170, MAIN)
    m.flow('Start', 'Merge')

    ox = 330
    m.service_task('Publish', 'Објава коментара', ox, MAIN, 'publish-comment',
                   inputs=[('=comment', 'text')],
                   outputs=[('=url', 'url')])
    m.flow('Merge', 'Publish')

    m.boundary_error('Blocked', 'Аутор блокиран', 'Publish', 'AUTHOR_BLOCKED', 'Author blocked',
                     side='top', label_at=(ox + 22, MAIN - 84))
    m.node('EndBlocked', 'endEvent', 'Одбијен: блокиран аутор', ox, 70, label_at=(ox + 26, 54))
    m.flow('Blocked', 'EndBlocked', points=[(ox, MAIN - 58), (ox, 88)])

    m.boundary_error('Link', 'Има линк', 'Publish', 'LINK', 'Comment contains a link',
                     side='bottom', label_at=(ox + 22, MAIN + 54))
    uy = 350
    m.user_task('RemoveLink', 'Уклањање линка', ox, uy, 'remove-link', 'administratori')
    m.flow('Link', 'RemoveLink', points=[(ox, MAIN + 58), (ox, uy - 40)])
    m.flow('RemoveLink', 'Merge', points=[(ox - 80, uy), (170, uy), (170, MAIN + 25)])

    m.boundary_timer('LinkDeadline', '1 дан', 'RemoveLink', 'P1D', dx=45,
                     label_at=(ox + 66, uy + 52))
    m.node('EndNotPublished', 'endEvent', 'Није објављен', ox + 160, uy + 100)
    m.flow('LinkDeadline', 'EndNotPublished',
           points=[(ox + 45, uy + 58), (ox + 45, uy + 100), (ox + 142, uy + 100)])

    m.boundary_timer('LinkRemind', '12 сати', 'RemoveLink', 'PT12H', interrupting=False, dx=-45,
                     label_at=(ox - 165, uy + 52))
    m.service_task('LinkReminder', 'Подсјетник администратору', ox - 45, uy + 185, 'send-reminder',
                   inputs=[('="administratori"', 'group'), ('=comment', 'text')])
    m.flow('LinkRemind', 'LinkReminder', points=[(ox - 45, uy + 58), (ox - 45, uy + 145)])
    m.node('EndLinkReminder', 'endEvent', 'Подсјетник послат', ox + 160, uy + 185)
    m.flow('LinkReminder', 'EndLinkReminder')

    m.node('EndPublished', 'endEvent', 'Објављен', ox + 180, MAIN)
    m.flow('Publish', 'EndPublished')
    m.save()


manifest = []

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    build('01-komentari-class4', 'Коментари: процес са прошлог часа', 0)
    build('02-komentari', 'Коментари: скрипт, worker-и и грешка', 1)
    build('03-komentari-rok', 'Коментари: рокови на прегледу', 2)
    build('04-komentari-link', 'Рјешење: уклањање линка са роком', 3)
    build_link_excerpt()
    (OUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
