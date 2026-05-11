import math
from IPython.display import display, Markdown

# === КОНСТАНТЫ ЗАДАЧИ ===
KoeffC = [5, 8]
MatOgr = [[1, 1], [5, 9]]
PravOgr = [6, 45]
NizhGr = [0.0, 0.0]

# === МОЙ СИМПЛЕКС-МЕТОД ===
def MoySimplyks(C, A, B):
    n = len(C)
    m = len(B)
    Tabl = []
    for i in range(m):
        Stroka = A[i][:] + [0.0] * m
        Stroka[n + i] = 1.0
        Stroka.append(B[i])
        Tabl.append(Stroka)
    TargetRow = [-val for val in C] + [0.0] * m + [0.0]
    Tabl.append(TargetRow)
    Bazis = list(range(n, n + m))
    It = 0
    while It < 100:
        It += 1
        StlbVhoda = -1
        MinVal = 0
        for j in range(n + m):
            if Tabl[m][j] < MinVal:
                MinVal = Tabl[m][j]
                StlbVhoda = j
        if StlbVhoda == -1:
            break
        StrVyhoda = -1
        MinRatio = 999999.0
        for i in range(m):
            if Tabl[i][StlbVhoda] > 1e-9:
                ratio = Tabl[i][-1] / Tabl[i][StlbVhoda]
                if ratio < MinRatio:
                    MinRatio = ratio
                    StrVyhoda = i
        if StrVyhoda == -1:
            return None, None
        Bazis[StrVyhoda] = StlbVhoda
        GlavEl = Tabl[StrVyhoda][StlbVhoda]
        for j in range(n + m + 1):
            Tabl[StrVyhoda][j] /= GlavEl
        for i in range(m + 1):
            if i != StrVyhoda:
                Mnog = Tabl[i][StlbVhoda]
                for j in range(n + m + 1):
                    Tabl[i][j] -= Mnog * Tabl[StrVyhoda][j]
    ItogZ = Tabl[m][-1]
    ItogX = [0.0] * n
    for i in range(m):
        if Bazis[i] < n:
            ItogX[Bazis[i]] = Tabl[i][-1]
    return ItogX, ItogZ

# === ОСЛАБЛЕННАЯ ЗАДАЧА ===
def SchetaemBezCelih(C, A, B, Lb):
    n = len(C)
    m = len(B)
    BNew = []
    for i in range(m):
        val = B[i]
        for j in range(n):
            val -= A[i][j] * Lb[j]
        BNew.append(val)
    for v in BNew:
        if v < -0.00001:
            return None, None
    XTmp, ZTmp = MoySimplyks(C, A, BNew)
    if XTmp is None:
        return None, None
    XReal = [XTmp[j] + Lb[j] for j in range(n)]
    return XReal, ZTmp

# === ГЛАВНЫЙ ЦИКЛ: ВЕТВЕЙ И ГРАНИЦ ===
AllNodes = []
NodeIdCounter = 0
MaxZ = -999999.0
OtvX = None
OtvY = None

RootNode = {
    "id": 0, "parent": None, "level": 0,
    "x": None, "y": None, "z": None,
    "status": "root", "branch_var": None, "branch_val": None,
    "constraints": [], "lb": list(NizhGr)
}
AllNodes.append(RootNode)
NodeIdCounter += 1
Stek = [RootNode]

while len(Stek) > 0:
    Curr = Stek.pop()
    MatA = [row[:] for row in MatOgr]
    MassB = PravOgr[:]
    for Idx, Tip, Znach in Curr["constraints"]:
        row = [0.0, 0.0]
        row[Idx] = 1.0
        MatA.append(row)
        MassB.append(Znach)

    XRes, ZRes = SchetaemBezCelih(KoeffC, MatA, MassB, Curr["lb"])

    if XRes is None:
        Curr["status"] = "infeasible"
        continue

    Curr["x"] = XRes[0]
    Curr["y"] = XRes[1]
    Curr["z"] = ZRes

    if ZRes <= MaxZ + 1e-6:
        Curr["status"] = "pruned"
        continue

    XCel = abs(XRes[0] - round(XRes[0])) < 1e-6
    YCel = abs(XRes[1] - round(XRes[1])) < 1e-6

    if XCel and YCel:
        if ZRes > MaxZ:
            MaxZ = ZRes
            OtvX = round(XRes[0])
            OtvY = round(XRes[1])
            Curr["status"] = "integer"
    else:
        if not XCel:
            Ind = 0
            Val = XRes[0]
        else:
            Ind = 1
            Val = XRes[1]

        Curr["status"] = "branched"
        Curr["branch_var"] = Ind
        Curr["branch_val"] = Val

        LeftNode = {
            "id": NodeIdCounter, "parent": Curr["id"], "level": Curr["level"] + 1,
            "x": None, "y": None, "z": None, "status": "",
            "branch_var": None, "branch_val": None,
            "constraints": Curr["constraints"] + [(Ind, '<=', math.floor(Val))],
            "lb": list(Curr["lb"])
        }
        AllNodes.append(LeftNode)
        NodeIdCounter += 1

        RightLb = list(Curr["lb"])
        RightLb[Ind] = max(RightLb[Ind], math.ceil(Val))
        RightNode = {
            "id": NodeIdCounter, "parent": Curr["id"], "level": Curr["level"] + 1,
            "x": None, "y": None, "z": None, "status": "",
            "branch_var": None, "branch_val": None,
            "constraints": list(Curr["constraints"]),
            "lb": RightLb
        }
        AllNodes.append(RightNode)
        NodeIdCounter += 1

        Stek.append(LeftNode)
        Stek.append(RightNode)

# === ВЫВОД ДЕРЕВА В НОУТБУК ===
def SdelayDerevoMarkdown():
    Txt = "## 🌳 Дерево решений (Branch & Bound)\n\n"
    Txt += "| Параметр | Значение |\n|---|---|\n"
    Txt += "| Целевая функция | `max Z = 5x + 8y` |\n"
    Txt += "| Ограничения | `x + y ≤ 6`, `5x + 9y ≤ 45` |\n"
    Txt += "| Тип переменных | Целые неотрицательные |\n\n"
    Txt += "### 📊 Структура поиска\n\n"

    # Сортирую узлы, чтобы в ноутбук шло сверху вниз по уровням
    SortedNodes = sorted(AllNodes, key=lambda nd: (nd["level"], nd["id"]))
    
    for nd in SortedNodes:
        # Отступ для вложенности (2 пробела на уровень + маркер списка)
        indent = "  " * nd["level"]
        
        # Определяю статус и эмодзи
        if nd["status"] == "infeasible":
            emoji, st = "❌", "нет допустимых точек"
        elif nd["status"] == "pruned":
            emoji, st = "✂️", "отсечено по границе"
        elif nd["status"] == "integer":
            emoji, st = "✅", "целое решение"
        elif nd["status"] == "branched":
            emoji, st = "🌿", "продолжаем ветвить"
        else:
            emoji, st = "📍", "корневая точка"

        # Формирую строку со значениями
        if nd["x"] is not None:
            vals = f"`x={nd['x']:.2f}, y={nd['y']:.2f}, Z={nd['z']:.2f}`"
        else:
            vals = "—"

        # Добавляю инфу о ветвлении если нужно
        extra = ""
        if nd["status"] == "branched":
            vname = "x" if nd["branch_var"]==0 else "y"
            extra = f" | ⤵️ `{vname} ≤ {math.floor(nd['branch_val'])}` и `{vname} ≥ {math.ceil(nd['branch_val'])}`"
        if nd["status"] == "integer" and nd["z"] == MaxZ:
            extra += " 🏆 **ОПТИМУМ**"

        # Добавляю накопленные ограничения
        constr = ""
        if nd["constraints"]:
            c_parts = []
            for idx, op, val in nd["constraints"]:
                c_parts.append(f"{'x' if idx==0 else 'y'} {op} {int(val) if val.is_integer() else val:.2f}")
            constr = f" 📌 `({', '.join(c_parts)})`"

        Txt += f"{indent}- **Node {nd['id']}** {emoji} {st}\n"
        Txt += f"{indent}  - {vals}{extra}{constr}\n\n"

    Txt += "\n---\n### 🎯 Итоговый ответ\n\n"
    if OtvX is not None:
        Txt += f"**x* = `{OtvX}`**  \n"
        Txt += f"**y* = `{OtvY}`**  \n"
        Txt += f"**Z* = `{int(MaxZ)}`**  \n"
        Txt += f"\n*Перебрано узлов:* `{len(AllNodes)}`\n"
    else:
        Txt += "Целочисленных решений не найдено."
    
    return Txt

# Вывожу прямо в ячейку ноутбука
display(Markdown(SdelayDerevoMarkdown()))