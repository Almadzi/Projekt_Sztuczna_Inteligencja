import math
import collections


class DecisionTreeNode:
    def __init__(self, attr=None, leadingVal=None, branches=None, decision=None):
        self.attr = attr
        self.leadingVal = leadingVal
        self.branches = branches if branches is not None else {}
        self.decision = decision

    def isLeaf(self):
        return self.decision is not None


def getLabels(tab, className='class'):
    return [at[className] for at in tab]


def isAllSameClass(tab, className='class'):
    if not tab:
        return False
    first = tab[0][className]
    return all(at[className] == first for at in tab)


def getMajority(tab, className='class'):
    if not tab:
        return None
    classes = getLabels(tab, className)
    return collections.Counter(classes).most_common(1)[0][0]


def entriopia(tab, className='class'):
    entr = 0
    labels = getLabels(tab, className)
    if not labels:
        return 0
    count = collections.Counter(labels)
    total = len(labels)
    for label in count:
        prob = count[label] / total
        if prob > 0:
            entr -= prob * math.log2(prob)
    return entr


def informationGain(tab, attr, className='class'):
    entr = entriopia(tab, className)
    entrSum = 0
    total = len(tab)

    attrVals = sorted(list(set(at[attr] for at in tab)))
    for val in attrVals:
        subset = [at for at in tab if at[attr] == val]
        if not subset:
            continue
        subsetEntr = entriopia(subset, className)
        entrSum += (len(subset) / total) * subsetEntr

    return total - entrSum


def bestAttr(tab, attrbs, className='class'):
    if not attrbs:
        return None

    bestAttribute = None
    maxGain = -1.0
    for attr in attrbs:
        gain = informationGain(tab, attr, className)
        if gain > maxGain:
            maxGain = gain
            bestAttribute = attr
    return bestAttribute


def treelearn(examples, attributes, defaultClass, classAttribute='class'):
    # 1. Jeżeli zbiór przykładów jest pusty, to zwróć wierzchołek oznaczony klasą domyślną.
    if not examples:
        return DecisionTreeNode(decision=defaultClass)
    # 2. Jeżeli wszystkie przykłady należą do tej samej klasy, to zwróć wierzchołek oznaczony tą klasą.
    if isAllSameClass(examples, classAttribute):
        return DecisionTreeNode(decision=examples[0][classAttribute])
    # 3. Jeżeli zbiór atrybutów jest pusty, to zwróć wierzchołek oznaczony klasą,
    #    która jest przypisana największej liczbie przykładów.
    if not attributes:
        majority = getMajority(examples, classAttribute)
        return DecisionTreeNode(decision=majority)
    # 4. Wybierz atrybut A i uczyń go korzeniem drzewa T.
    best = bestAttr(examples, attributes, classAttribute)
    # Jeśli żaden atrybut nie daje zysku (np. wszystkie mają gain=0) lub lista atrybutów pusta
    if best is None:
        return DecisionTreeNode(decision=getMajority(examples, classAttribute))
    tree = DecisionTreeNode(attr=best)
    # 5. nowa_klasa_domyślna = klasa przypisana największej liczbie przykładów (w bieżącym zbiorze)
    newDefaultClass = getMajority(examples, classAttribute)
    attrVals = sorted(list(set(at[best] for at in examples)))
    remaining = [attr for attr in attributes if attr != best]
    # 6. Dla każdej wartości W atrybutu A:
    for val in attrVals:
        subset = [ex for ex in examples if ex[best] == val]
        subtree = treelearn(subset, remaining, newDefaultClass, classAttribute)
        subtree.leadingVal = val
        tree.branches[val] = subtree
    return tree


def decision(tree: DecisionTreeNode, instance):
    node = tree
    while not node.isLeaf():
        attr = node.attr
        if attr not in instance:
            return None
        val = instance[attr]
        if val in node.branches:
            node = node.branches[val]
        else:
            return None
    return node.decision

def printTree(tree: DecisionTreeNode, indent=""):
    if tree.isLeaf():
        print(f"{indent}=> {tree.decision}")
    else:
        for val, branch in tree.branches.items():
            print(f"{indent}{tree.attr} = {val}")
            printTree(branch, indent + "  ")


