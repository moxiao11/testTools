"""Generate the public MoGrade manifest from the Fa26 test selectors and our JUnit tests."""
import hashlib
import json
from pathlib import Path
import re
from setup61b import SOURCES

ROOT = Path(__file__).resolve().parent
# Each entry is (Chinese topic, selector shown in the UI, optional public JUnit selectors).
# Prefix an optional question's title with *. No wildcard discovery of student tests.
specs = {}


def add(key, title, *groups, folder=None):
    specs[key] = (title, groups, folder or key)


add('hw01', '环境配置与算术', ('修复加法，保留乘法', 'Arithmetic',
    'ArithmeticTest testProduct testSum'))
add('hw02', 'Java 入门', ('五行星号', 'starTriangle5'), ('任意行三角形', 'starTriangle'),
    ('逆序下标', 'printIndexed'), ('字符翻倍', 'doubleUp'))
add('hw03', '整数链表与断点', ('原地递归', 'incrRecursiveDestructive',
    'IntListRequiredTests testIncrRecursiveDestructive'), ('前五项', 'firstFiveNumbers',
    'IntListRequiredTests testFirstFiveNumbers'), ('条件断点', 'middleNumber',
    'IntListRequiredTests testMiddleNumber'))
add('hw05', '二叉搜索树映射', ('映射接口', 'BSTMap',
    'TestBSTMap sanityGenericsTest sanityClearTest sanityContainsKeyTest sanityGetTest sanitySizeTest sanityPutTest containsKeyNullTest treeTest'),
    ('*键集与删除', 'keySet / remove', 'TestBSTMapExtra sanityKeySetTest testRemoveRoot testRemoveThreeCases testRemoveRootEdge'))
add('hw07', '哈希表', ('分桶与扩容', 'MyHashMap',
    'hashmap.TestMyHashMap testGenerics testClear testContainsKey testGet testSize testPut testFunctionality testResize testEdgeCases'),
    ('*键集与删除', 'keySet / remove', 'hashmap.TestMyHashMapExtra testRemove testRemoveThreeCases sanityKeySetTest'))
add('lab02', '语法与调试器', ('猫的重量', 'Cat', 'syntaxexercises.CatTest testIsHeavierThan testTotalWeight testMain'),
    ('列表', 'ListExercises', 'syntaxexercises.ListExercisesTest testEvens testDoubleAll'),
    ('词频', 'MapExercises', 'syntaxexercises.MapExercisesTest testCountWords testCountWordsEmpty testCountWordsAllSame'),
    ('三轮断点调试', 'BombMain', 'bomb.BombTest testBombPhase0 testBombPhase1 testBombPhase2'))
add('lab03', '链表与引用', ('替换节点值', 'IntList',
    'intlist.IntListTest testReplace testReplaceAbsentValue testReplaceNonDestructive testReplaceNonDestructiveIsNonDestructive testReplaceRecursive'),
    ('按位置插入', 'SLList', 'sllist.SLListTest testInsertMiddle testInsertFront testInsertPastEnd testInsertEmpty testInsertUpdatesSize'),
    ('*修复台阶', 'stairify', 'intlist.IntListTest testStairifyBrokenStair testStairifyPartiallyBroken testStairifyAlreadyStair testStairifyNegatives'))
add('lab05', '自然顺序与比较器', ('恒星质量', 'Star.compareTo'),
    ('字符计数', 'WordComparators',
    'TestWordComparators testGetXEqualCounts testGetXMoreInFirst testGetXFewerInFirst testGetXCaseSensitive testGetXEmptyVsSome testGetCharMoreInFirst testGetCharTieIsZero testGetCharZeroVsSome testGetCharNeitherHasChar testGetCharListMoreInFirstVowels testGetCharListTieIsZeroVowels testGetCharListZeroVsSomeVowels testGetCharListNeitherHasChars testGetCharListEmptyListAlwaysTie'),
    ('找出最大值', 'WordFinder', 'TestWordFinder testFindMaxOnMComparator testFindMaxOnGetCharListComparator'))
add('lab06', '并查集', ('合并与路径压缩', 'UnionFind',
    'UnionFindTest initialStateTest illegalFindTest basicUnionTest sameUnionTest pathCompressionTest unionPathCompressionTest completeMethodTest'))
add('lab07', '计时实验', ('计时表', 'Experiments'), ('动态数组', 'AList'))
add('lab09', '图的遍历', ('深度优先', 'Lab9DFS', 'lab9algorithms.Lab9DFSTest tiny pathBothEnds lectureTreeOrders cycleOrders disconnectedOrders city badArguments'),
    ('广度优先', 'Lab9BFS', 'lab9algorithms.Lab9BFSTest tiny lectureTreeOrders lectureTreeDistances cycleOrder disconnectedOrder city everyNodeOnce badArguments'),
    ('*最短路径', 'Lab9Dijkstras', 'lab9algorithms.Lab9DijkstrasTest source weightsMatter unreachable otherSource badSource cityGraph'))
add('lab10', '最短路径与哈希分布', ('最短路径', 'Lab10Dijkstras',
    'lab10algorithms.Lab10DijkstrasTest source weightsMatter unreachable otherSource badSource cityGraph'),
    ('相等性与完美散列', 'SimpleOomage', 'TestSimpleOomage testEquals testHashCodeDeterministic'),
    ('分桶是否均匀', 'haveNiceHashCodeSpread'))
add('lab11', '图像接缝裁剪', ('累计能量', 'computeM', 'SeamCarverTest testComputeMOnSpecGrid'),
    ('最优接缝', 'findSeamFromM', 'SeamCarverTest testFindSeamFromMOnSpecGrid testFindVerticalSeamIsSeamFromM testVerticalSeam6x5 testHorizontalSeam6x5 testRemoveVerticalSeam testRemoveHorizontalSeam testAllReferenceImages'))
add('proj0', '粒子模拟器', ('颜色与移动', 'Particle', 'TestParticle testColor testMoveInto'),
    ('坠落与水流', 'fall / flow', 'TestParticle testFall testFlow',
     'TestParticleSimulator testFallVisual testBarrierDoesntFall testTickWithFlow testFallingWaterDoesNotFlow'),
    ('生长、寿命与燃烧', 'grow / burn',
     'TestParticleSimulator testGrow testLifeSpan testBurn testGrowFlower testGrowDoesNotOverwriteOccupiedNeighbors testGrowGivesFreshLifespan'))
add('proj1a', '给双端队列写测试', ('测试有效性', 'LinkedListDeque61BTest'), folder='proj1')
add('proj1b', '链表双端队列', ('两端操作与快照', 'LinkedListDeque61B'), ('随机访问与递归', 'get / getRecursive'), folder='proj1')
add('proj2', '循环数组双端队列', ('两端操作与扩缩容', 'ArrayDeque61B'), ('迭代与对象方法', 'iterator / equals / toString'))
add('proj2-extra', '声音合成（选做）', ('弦的采样与更新', 'GuitarString',
    'GuitarStringTest testSample testTic testTicCalculations testBufferLength'))
add('proj3', '渗流模型', ('开放与连通', 'Percolation', 'PercolationTest basicTest oneByOneTest'), ('回流与边界', 'isFull'))
add('proj4a', '历年词频', ('时间序列', 'TimeSeries', 'TimeSeriesTest testFromSpec testEmptyBasic'),
    ('词频索引', 'NGramMap'))
add('proj4c', 'WordNet 下位词', ('单词查询', 'HyponymsHandler'), ('多词交集', 'AutograderBuddy'), folder='proj4cd')
add('proj4d', '按词频筛选下位词', ('按区间总次数选词', 'AutograderBuddy'), folder='proj4cd')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def manifest():
    catalog = {}
    for key, (title, questions, folder) in specs.items():
        entry = dict(title=title, lang='Java 25', folder=folder)
        if key.startswith('proj'):
            entry['code'] = 'P' + key[4:].upper().replace('-EXTRA', '+')
        for track in ('course', 'extra'):
            path = ROOT/'cases'/key/(track+'.java')
            code = path.read_bytes() if path.exists() else b''
            local = re.findall(r'@Test\s+void (q\d+_\w+)\(', code.decode())
            groups = {}
            for i, (name, selector, *classes) in enumerate(questions, 1):
                q = 'q'+str(i)
                tests = []
                if track == 'course':
                    for desc in classes:
                        cls, *methods = desc.split()
                        tests += [cls+'#'+m for m in methods]
                tests += ['MoChecks#'+m for m in local if m.startswith(q+'_')]
                if tests:
                    groups[q] = dict(title=name.lstrip('*'), optional=name.startswith('*'),
                                     selectors=[selector], tests=tests,
                                     labels=[t.split('#')[1].split('_', 1)[-1] if t.startswith('MoChecks#')
                                             else t.split('#')[1] for t in tests])
                else:
                    assert track == 'extra', (key, q)
            assert any(not g['optional'] for g in groups.values()), key
            flat = [t for g in groups.values() for t in g['tests']]
            assert len(flat) == len(set(flat)) and sum(t.startswith('MoChecks#') for t in flat) == len(local)
            entry[track] = groups
            source = json.dumps(SOURCES, sort_keys=True).encode()
            extra_files = [ROOT/'Runner.java']
            if key == 'proj1a':
                extra_files.append(ROOT/'Probe.java')
            if key.startswith('proj4'):
                extra_files += sorted((ROOT/'fixture').glob('*.txt'))
            checksum = digest(source + b''.join(p.read_bytes() for p in extra_files) +
                              code + json.dumps(groups, sort_keys=True).encode())
            entry[track+'Version'] = f'cs61b-fa26-{key}-{track}-{checksum[:12]}'
        catalog['cs61b-'+key] = entry
    return catalog


if __name__ == '__main__':
    (ROOT/'catalog.json').write_text(json.dumps(manifest(), ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
