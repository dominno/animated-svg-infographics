"""Parse the small versioned scene format without accepting executable content."""
import math
import re
import unicodedata
from urllib.parse import urlsplit

from .models import Edge, Node, Scene, SceneError, Source

IDENTIFIER = re.compile(r'[a-z][a-z0-9-]{0,39}\Z')
ROOT_FIELDS = {'version', 'title', 'description', 'layout', 'theme', 'width', 'height',
               'duration', 'language', 'nodes', 'edges', 'sources'}


def _record(value, allowed, path):
    if not isinstance(value, dict):
        raise SceneError(path + ' must be an object')
    unknown = set(value) - allowed
    if unknown:
        raise SceneError(path + ' has unknown fields: ' + ', '.join(sorted(map(ascii, unknown))))
    return value


def _text(value, path, limit, empty=False, multiline=False):
    if not isinstance(value, str) or (not empty and not value.strip()):
        raise SceneError(path + ' must be a ' + ('nonempty ' if not empty else '') + 'string')
    if len(value) > limit:
        raise SceneError('{} exceeds {} characters'.format(path, limit))
    for char in value:
        if multiline and char == '\n':
            continue
        if unicodedata.category(char) in ('Cc', 'Cf', 'Cs') or char in ('\ufffe', '\uffff'):
            raise SceneError(path + ' contains a control or invalid XML/Unicode character')
    return value


def _identifier(value, path):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise SceneError(path + ' must match [a-z][a-z0-9-]{0,39}')
    return value


def _choice(value, choices, path):
    if not isinstance(value, str) or value not in choices:
        raise SceneError(path + ' must be one of ' + ', '.join(choices))
    return value


def _number(value, path, minimum, maximum, integer=False):
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or (isinstance(value, float) and not math.isfinite(value))):
        raise SceneError(path + ' must be a finite number')
    if not minimum <= value <= maximum or (integer and int(value) != value):
        raise SceneError('{} must be {}between {} and {}'.format(
            path, 'an integer ' if integer else '', minimum, maximum))
    return int(value) if integer else float(value)


def _items(value, path, minimum=0, maximum=None):
    if not isinstance(value, list):
        raise SceneError(path + ' must be an array')
    if len(value) < minimum or (maximum is not None and len(value) > maximum):
        raise SceneError('{} must contain {}–{} items'.format(path, minimum, maximum))
    return value


def _unique(values, path):
    if len(values) != len(set(values)):
        raise SceneError(path + ' contains duplicate IDs')


def _source(data, index):
    path = 'sources[{}]'.format(index)
    item = _record(data, {'id', 'title', 'url'}, path)
    identifier = _identifier(item.get('id'), path + '.id')
    title = _text(item.get('title'), path + '.title', 200)
    url = _text(item.get('url'), path + '.url', 2048)
    try:
        parsed = urlsplit(url)
        valid = (parsed.scheme in ('http', 'https') and parsed.hostname
                 and not any(char.isspace() for char in url)
                 and not parsed.username and not parsed.password)
        parsed.port  # Reject malformed ports as well as malformed IPv6 addresses.
    except ValueError:
        valid = False
    if not valid:
        raise SceneError(path + '.url must be an absolute HTTP(S) URL without credentials')
    return Source(identifier, title, url)


def _node(data, index, known_sources):
    path = 'nodes[{}]'.format(index)
    item = _record(data, {'id', 'label', 'detail', 'evidence', 'source_ids'}, path)
    identifier = _identifier(item.get('id'), path + '.id')
    label = _text(item.get('label'), path + '.label', 120)
    detail = _text(item.get('detail', ''), path + '.detail', 360, empty=True, multiline=True)
    evidence = _choice(item.get('evidence', 'illustrative'),
                       ('illustrative', 'user-provided', 'sourced'), path + '.evidence')
    sources = tuple(_identifier(value, path + '.source_ids') for value in
                    _items(item.get('source_ids', []), path + '.source_ids'))
    _unique(sources, path + '.source_ids')
    if set(sources) - known_sources:
        raise SceneError(path + ' references an unknown source ID')
    if evidence == 'sourced' and not sources:
        raise SceneError(path + ' is sourced but has no source_ids')
    return Node(identifier, label, detail, evidence, sources)


def _edge(data, index, known_nodes):
    path = 'edges[{}]'.format(index)
    item = _record(data, {'id', 'from', 'to', 'label'}, path)
    identifier = _identifier(item.get('id'), path + '.id')
    start = _identifier(item.get('from'), path + '.from')
    end = _identifier(item.get('to'), path + '.to')
    if start not in known_nodes or end not in known_nodes:
        raise SceneError(path + ' references an unknown node ID')
    if start == end:
        raise SceneError(path + ' cannot connect a node to itself')
    return Edge(identifier, start, end, _text(item.get('label', ''), path + '.label', 40, empty=True))


def parse_scene(data):
    """Validate all source references and both delivery layouts; never mutate input."""
    item = _record(data, ROOT_FIELDS, 'scene')
    if type(item.get('version')) is not int or item['version'] != 1:
        raise SceneError('version must be the integer 1')
    sources = tuple(_source(value, i) for i, value in
                    enumerate(_items(item.get('sources', []), 'sources')))
    _unique([source.id for source in sources], 'sources')
    nodes = tuple(_node(value, i, {s.id for s in sources}) for i, value in
                  enumerate(_items(item.get('nodes'), 'nodes', 1, 8)))
    _unique([node.id for node in nodes], 'nodes')
    edges = tuple(_edge(value, i, {n.id for n in nodes}) for i, value in
                  enumerate(_items(item.get('edges', []), 'edges', maximum=12)))
    _unique([edge.id for edge in edges], 'edges')
    scene = Scene(
        _text(item.get('title'), 'title', 180),
        _text(item.get('description', ''), 'description', 1600, empty=True, multiline=True),
        _choice(item.get('layout', 'process'), ('process', 'architecture', 'comparison'), 'layout'),
        _choice(item.get('theme', 'light'), ('light', 'dark', 'blueprint'), 'theme'),
        _number(item.get('width', 1120), 'width', 360, 3840, integer=True),
        _number(item.get('height', 640), 'height', 240, 4096, integer=True),
        _number(item.get('duration', 4), 'duration', 2, 5), nodes, edges, sources,
        _choice(item.get('language', 'en'), ('en', 'pl'), 'language'))
    if scene.layout == 'comparison' and scene.edges:
        raise SceneError('comparison represents parallel options and accepts no edges')
    # Both published variants must fit; validation must not approve lossy output.
    from .layout import layout_scene
    layout_scene(scene)
    layout_scene(scene, compact=True)
    return scene
