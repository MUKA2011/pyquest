"""Chapter 6 — 列表仓库 · 列表与元组 (10 levels).

Authored as Python strings so Markdown and code blocks are easy to edit;
tools/build_content.py turns this into data/levels.json.
"""

from content._common import L, t

LEVELS = [
    L(
        6, 1,
        "货架上的坐标",
        "用 split() 创建列表，通过索引和 len() 取出元素",
        2,
        ["列表", "索引", "len()"],
        lesson=r"""
        ## 把东西排成一列

        列表用方括号 `[]` 表示，元素之间用逗号分隔，并且有顺序：

        ```python
        shelf = ["ink", "paper", "pen"]
        print(shelf[0])    # ink
        print(shelf[-1])   # pen
        print(len(shelf))  # 3
        ```

        - 列表索引同样从 0 开始，也可以用负数从末尾数。
        - `shelf[1] = "brush"` 可以修改指定位置。
        - 除了直接写列表字面量，也可以用 `line.split()` 得到由若干段组成的列表（第 5 章学过）。
        """,
        task=r"""
        请读入一行由单个空格分隔的单词（至少 3 个），用 `split()` 把它们存入列表。依次输出四行：

        ```text
        第一个单词：<列表第 1 项>
        第三个单词：<列表第 3 项>
        最后一个单词：<列表最后一项>
        单词总数：<列表长度>
        ```

        例如输入 `red green blue yellow purple`，应输出：

        ```text
        第一个单词：red
        第三个单词：blue
        最后一个单词：purple
        单词总数：5
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        words = input().split()
        print(f"第一个单词：{words[0]}")
        print(f"第三个单词：{words[2]}")
        print(f"最后一个单词：{words[-1]}")
        print(f"单词总数：{len(words)}")
        """,
        hints=[
            '用 `input().split()` 可以把一行单词直接变成列表。',
            '第一个单词是索引 `0`，第三个是索引 `2`，最后一个是索引 `-1`；单词总数用 `len()`。',
            '按顺序输出四个标签；最后一个单词用 `words[-1]` 取得，不要写死成固定索引；`input()` 不要加提示语。',
        ],
        tests=[
            t("五个单词", "第一个单词：red\n第三个单词：blue\n最后一个单词：purple\n单词总数：5", input="red green blue yellow purple\n"),
            t("三个单词", "第一个单词：sun\n第三个单词：star\n最后一个单词：star\n单词总数：3", input="sun moon star\n"),
            t("六个单词", "第一个单词：alpha\n第三个单词：gamma\n最后一个单词：zeta\n单词总数：6", input="alpha beta gamma delta epsilon zeta\n"),
            t("四个单词", "第一个单词：a\n第三个单词：c\n最后一个单词：d\n单词总数：4", input="a b c d\n"),
        ],
        needs_input=True,
    ),
    L(
        6, 2,
        "仓库大巡游",
        "遍历列表、累加求和并计算平均值",
        2,
        ["列表遍历", "累加", "平均值"],
        lesson=r"""
        ## 把列表从头看到尾

        用 `for` 循环可以依次取出列表里的每个元素：

        ```python
        prices = [12, 7, 20]
        total = 0
        for price in prices:
            total += price
        print(total)   # 39
        ```

        - 循环变量 `price` 依次代表列表中的每个元素。
        - 如果列表里是字符串数字，需要先用 `int()` 转换再累加。
        - 平均值可以用“总和 ÷ 个数”计算；输出时在 f-string 里用 `:.2f` 保留两位小数。
        """,
        task=r"""
        请读入一行整数（用空格分隔，至少 1 个），把它们逐个转成整数并求和，然后输出两行：

        ```text
        总和：<所有整数之和>
        平均值：<总和 ÷ 个数，保留两位小数>
        ```

        例如输入 `80 90 100`，应输出：

        ```text
        总和：270
        平均值：90.00
        ```

        平均值保留两位小数；不要给 `input()` 加提示语。
        """,
        solution="""
        parts = input().split()
        total = 0
        for part in parts:
            total += int(part)
        print(f"总和：{total}")
        print(f"平均值：{total / len(parts):.2f}")
        """,
        hints=[
            '先用 `parts = input().split()` 得到字符串列表，再遍历它们并转成整数累加。',
            '循环里写 `total += int(part)`；循环结束后用 `len(parts)` 求个数，用 `total / len(parts)` 求平均值。',
            '输出顺序是先“总和”后“平均值”；平均值用 `:.2f` 保留两位小数；`input()` 不要加提示语。',
        ],
        tests=[
            t("80 90 100", "总和：270\n平均值：90.00", input="80 90 100\n"),
            t("1 2 3 4", "总和：10\n平均值：2.50", input="1 2 3 4\n"),
            t("单个整数", "总和：5\n平均值：5.00", input="5\n"),
            t("包含负数", "总和：10\n平均值：3.33", input="-5 5 10\n"),
        ],
        needs_input=True,
    ),
    L(
        6, 3,
        "仓库管理员",
        "用 append()、insert()、remove()、pop() 管理列表",
        2,
        ["append()", "insert()", "remove()", "pop()"],
        lesson=r"""
        ## 列表会变长，也会变短

        列表是可变序列，很多方法会**直接修改原列表**：

        ```python
        tools = ["pencil", "ruler"]
        tools.append("eraser")        # 末尾加一个元素
        tools.insert(0, "crayon")     # 在索引 0 处插入
        tools.remove("ruler")         # 删除第一次出现的 "ruler"
        removed = tools.pop()         # 删除并取出最后一个元素
        print(tools)                  # ['crayon', 'pencil']
        print(removed)                # eraser
        ```

        - `append(x)` 只能加在末尾，`insert(i, x)` 可以插到指定位置（原位置及之后的元素后移）。
        - `remove(x)` 按值删除第一个匹配元素；`pop()` 默认删除最后一个，也可以 `pop(i)` 删除指定索引并返回它。
        - 这些方法不需要重新赋值，例如直接写 `tools.append(...)`；如果把 `pop()` 的结果保存下来，就能知道删掉了什么。
        """,
        task=r"""
        请读入 5 行：

        1. 初始单词列表（一行，单词之间用单个空格分隔，至少 2 个单词）
        2. 要 append 到末尾的单词
        3. 要 insert 到索引 1 位置的单词
        4. 要从列表中 remove 的单词（它至少出现一次，只删除第一次出现的那个）
        5. 要 pop 的索引（整数，保证在列表范围内）

        第 2、3、4 行各是一个不含空格的单词。请按顺序执行 append、insert、remove、pop，然后输出两行：

        ```text
        被弹出的元素：<pop 取出的单词>
        最终列表：<列表>
        ```

        例如输入：

        ```text
        red green blue
        yellow
        pink
        green
        0
        ```

        应输出：

        ```text
        被弹出的元素：red
        最终列表：['pink', 'blue', 'yellow']
        ```

        直接输出列表即可；不要给 `input()` 加提示语。
        """,
        solution="""
        items = input().split()
        to_append = input()
        to_insert = input()
        to_remove = input()
        pop_index = int(input())
        items.append(to_append)
        items.insert(1, to_insert)
        items.remove(to_remove)
        popped = items.pop(pop_index)
        print(f"被弹出的元素：{popped}")
        print(f"最终列表：{items}")
        """,
        hints=[
            '先把 5 行分别读进来；初始列表用 `split()` 得到，然后按顺序调用四个列表方法。',
            '`append(x)` 加在末尾，`insert(1, x)` 插到索引 1，`remove(x)` 删除第一次出现，`popped = items.pop(index)` 删除并取出指定位置。',
            '注意第 5 行要用 `int(input())` 读成整数；`pop()` 的返回值要保存下来，先输出“被弹出的元素：”，再输出“最终列表：”；`input()` 不要加提示语。',
        ],
        tests=[
            t("red green blue 样例", "被弹出的元素：red\n最终列表：['pink', 'blue', 'yellow']", input="red green blue\nyellow\npink\ngreen\n0\n"),
            t("弹出中间元素", "被弹出的元素：c\n最终列表：['a', 'x', 'd', 'e']", input="a b c d\ne\nx\nb\n2\n"),
            t("remove 只删第一个", "被弹出的元素：three\n最终列表：['five', 'two', 'one', 'four']", input="one two one three\nfour\nfive\none\n3\n"),
        ],
        needs_input=True,
    ),
    L(
        6, 4,
        "切下一段货架",
        "用列表切片取出前后、中间和倒序的片段",
        2,
        ["列表切片", "步长", "倒序"],
        lesson=r"""
        ## 列表切片

        列表切片和字符串切片的写法相同，返回一个**新列表**：

        ```python
        numbers = [10, 20, 30, 40, 50]
        print(numbers[1:4])    # [20, 30, 40]
        print(numbers[:2])     # [10, 20]
        print(numbers[-2:])    # [40, 50]
        print(numbers[::2])    # [10, 30, 50]
        print(numbers[::-1])   # [50, 40, 30, 20, 10]
        ```

        - 切片包含起点、不包含终点。
        - 起点、终点可以省略；步长可以为正或为负。
        - 切片不会改变原列表，除非你把切片结果重新赋值。
        """,
        task=r"""
        请读入一行由单个空格分隔的单词（至少 3 个），存入列表后输出五行：

        ```text
        第2到第4个：<对应的切片结果>
        前三个：<前三个单词组成的列表>
        后三个：<后三个单词组成的列表>
        隔一个取一个：<从左端开始每次跳过一个>
        倒序：<反转后的列表>
        ```

        如果单词不足 4 个，“第2到第4个”会自动截断到末尾。例如输入 `amber birch cedar dune ember`，应输出：

        ```text
        第2到第4个：['birch', 'cedar', 'dune']
        前三个：['amber', 'birch', 'cedar']
        后三个：['cedar', 'dune', 'ember']
        隔一个取一个：['amber', 'cedar', 'ember']
        倒序：['ember', 'dune', 'cedar', 'birch', 'amber']
        ```

        需要输出列表本身（包括方括号和引号）；不要给 `input()` 加提示语。
        """,
        solution="""
        items = input().split()
        print(f"第2到第4个：{items[1:4]}")
        print(f"前三个：{items[:3]}")
        print(f"后三个：{items[-3:]}")
        print(f"隔一个取一个：{items[::2]}")
        print(f"倒序：{items[::-1]}")
        """,
        hints=[
            '切片写在方括号里：`items[开始:结束]`，索引从 0 开始，结束位置不包含在结果中。',
            '第 2 到第 4 个用 `items[1:4]`；前三个 `items[:3]`；后三个 `items[-3:]`；隔一个 `items[::2]`；倒序 `items[::-1]`。',
            '有 3 个单词时 `items[1:4]` 只会得到 2 个元素，这是正常的；每行直接输出列表，不要用 `join()`；检查单词数量和标签顺序。',
        ],
        tests=[
            t("五个单词", "第2到第4个：['birch', 'cedar', 'dune']\n前三个：['amber', 'birch', 'cedar']\n后三个：['cedar', 'dune', 'ember']\n隔一个取一个：['amber', 'cedar', 'ember']\n倒序：['ember', 'dune', 'cedar', 'birch', 'amber']", input="amber birch cedar dune ember\n"),
            t("三个单词", "第2到第4个：['green', 'blue']\n前三个：['red', 'green', 'blue']\n后三个：['red', 'green', 'blue']\n隔一个取一个：['red', 'blue']\n倒序：['blue', 'green', 'red']", input="red green blue\n"),
            t("七个单词", "第2到第4个：['two', 'three', 'four']\n前三个：['one', 'two', 'three']\n后三个：['five', 'six', 'seven']\n隔一个取一个：['one', 'three', 'five', 'seven']\n倒序：['seven', 'six', 'five', 'four', 'three', 'two', 'one']", input="one two three four five six seven\n"),
        ],
        needs_input=True,
    ),
    L(
        6, 5,
        "给货物排排队",
        "用 sorted() 排序，用 reverse() 原地反转列表",
        2,
        ["sorted()", "sort()", "reverse()"],
        lesson=r"""
        ## 排好队，再倒过来

        `sorted()` 返回一个排好序的**新列表**，原列表顺序不变；`.sort()` 则直接修改原列表：

        ```python
        colors = ["teal", "amber", "coral"]
        ordered = sorted(colors)
        print(colors)    # ['teal', 'amber', 'coral']
        print(ordered)   # ['amber', 'coral', 'teal']
        ```

        反转列表：

        ```python
        colors.reverse()      # 原地反转
        print(colors)         # ['coral', 'amber', 'teal']
        ```

        - `sorted(列表)` 不会改变原列表；`列表.sort()` 会直接排序原列表。
        - `列表.reverse()` 会原地反转，不返回新列表；`列表[::-1]` 则返回反转后的新列表。
        - 对字符串列表排序时按字母顺序，大小写和字符编码会影响顺序。
        """,
        task=r"""
        请读入一行由单个空格分隔的英文单词（全部小写，至少 2 个），输出两行：

        1. 用 `sorted()` 得到按字母升序排列的新列表，输出“升序：<列表>”
        2. 用 `reverse()` 把原列表原地反转，输出“反转：<列表>”

        例如输入 `pear apple orange banana`，应输出：

        ```text
        升序：['apple', 'banana', 'orange', 'pear']
        反转：['banana', 'orange', 'apple', 'pear']
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        items = input().split()
        ascending = sorted(items)
        items.reverse()
        print(f"升序：{ascending}")
        print(f"反转：{items}")
        """,
        hints=[
            '`sorted(items)` 会返回升序的新列表；`items.reverse()` 会直接反转原列表。',
            '先写 `ascending = sorted(items)`，再写 `items.reverse()`。注意 `reverse()` 没有返回值，不要写 `items = items.reverse()`。',
            '先输出“升序”再输出“反转”；两个都是列表，直接放进 f-string；输入单词全是小写。',
        ],
        tests=[
            t("四个水果", "升序：['apple', 'banana', 'orange', 'pear']\n反转：['banana', 'orange', 'apple', 'pear']", input="pear apple orange banana\n"),
            t("重复单词", "升序：['a', 'b', 'b', 'c']\n反转：['c', 'b', 'a', 'b']", input="b a b c\n"),
            t("三个水果", "升序：['apple', 'cherry', 'mango']\n反转：['cherry', 'apple', 'mango']", input="mango apple cherry\n"),
        ],
        needs_input=True,
    ),
    L(
        6, 6,
        "仓库寻物",
        "用 in 判断成员，用 count() 和 index() 查找",
        2,
        ["in", "count()", "index()"],
        lesson=r"""
        ## 有没有？有几个？

        `in` 用来判断一个元素是否在列表中，`count()` 统计出现次数，`index()` 返回第一次出现的索引：

        ```python
        tools = ["hammer", "saw", "hammer", "tape"]
        print("saw" in tools)          # True
        print(tools.count("hammer"))   # 2
        print(tools.index("saw"))      # 1
        ```

        - `x in 列表` 返回 `True` 或 `False`。
        - `index(x)` 在找不到时会报 `ValueError`，所以先判断 `x in 列表` 再调用它更安全。
        - 这几个操作都按值比较，区分大小写。
        """,
        task=r"""
        请读入两行：

        1. 第一行是若干个小写英文单词（用单个空格分隔，至少 1 个）
        2. 第二行是要查找的目标单词

        输出三行：

        ```text
        是否在列表中：<是 或 否>
        出现次数：<目标单词出现的次数>
        第一次出现的位置：<索引，找不到时为 -1>
        ```

        例如输入：

        ```text
        pen pencil pen book
        pen
        ```

        应输出：

        ```text
        是否在列表中：是
        出现次数：2
        第一次出现的位置：0
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        words = input().split()
        target = input()
        if target in words:
            print("是否在列表中：是")
            print(f"出现次数：{words.count(target)}")
            print(f"第一次出现的位置：{words.index(target)}")
        else:
            print("是否在列表中：否")
            print(f"出现次数：{words.count(target)}")
            print("第一次出现的位置：-1")
        """,
        hints=[
            '先用 `target in words` 判断是否存在；`words.count(target)` 可以统计出现次数。',
            '如果存在，用 `words.index(target)` 找第一次出现的位置；如果不存在，位置输出 -1。',
            '目标不存在时，“是否在列表中”要输出“否”，次数是 0，位置是 -1；三行的标签和中文冒号要与题目一致；`input()` 不要加提示语。',
        ],
        tests=[
            t("pen 出现两次", "是否在列表中：是\n出现次数：2\n第一次出现的位置：0", input="pen pencil pen book\npen\n"),
            t("目标不存在", "是否在列表中：否\n出现次数：0\n第一次出现的位置：-1", input="pen pencil pen book\neraser\n"),
            t("book 只出现一次", "是否在列表中：是\n出现次数：1\n第一次出现的位置：3", input="pen pencil pen book\nbook\n"),
            t("a 出现三次", "是否在列表中：是\n出现次数：3\n第一次出现的位置：0", input="a b a c a\na\n"),
        ],
        needs_input=True,
    ),
    L(
        6, 7,
        "清单自动生成",
        "用列表推导式生成平方列表并筛选偶数",
        2,
        ["列表推导式", "筛选"],
        lesson=r"""
        ## 一行写出一个新列表

        列表推导式可以把“遍历 + 计算/筛选”写在一行里：

        ```python
        lengths = [3, 6, 9]
        doubled = [n * 2 for n in lengths]
        big = [n for n in lengths if n > 4]
        print(doubled)   # [6, 12, 18]
        print(big)       # [6, 9]
        ```

        - 基本格式：`[表达式 for 变量 in 列表]`。
        - 想筛选就加 `if 条件`：`[表达式 for 变量 in 列表 if 条件]`，只有满足条件的元素才会进入结果。
        - 也可以用它把字符串列表转成整数列表：`[int(x) for x in parts]`。
        """,
        task=r"""
        请读入一行整数（用空格分隔，至少 1 个），输出两行：

        ```text
        平方：<每个数的平方组成的列表>
        偶数：<其中的偶数组成的列表>
        ```

        两个列表都保持输入顺序；偶数包括 0 和负偶数。例如输入 `1 2 3 4`，应输出：

        ```text
        平方：[1, 4, 9, 16]
        偶数：[2, 4]
        ```

        请使用列表推导式完成；不要给 `input()` 加提示语。
        """,
        solution="""
        nums = [int(x) for x in input().split()]
        print(f"平方：{[x * x for x in nums]}")
        print(f"偶数：{[x for x in nums if x % 2 == 0]}")
        """,
        hints=[
            '先用一个列表推导式把输入的字符串转成整数列表；再写两个推导式分别得到平方和偶数。',
            '转换可以写 `nums = [int(x) for x in input().split()]`；平方是 `[x * x for x in nums]`；偶数是 `[x for x in nums if x % 2 == 0]`。',
            '偶数判断用 `x % 2 == 0`，这样 0 和负偶数也会被选中；两个结果都是列表，直接放进 f-string；顺序是“平方”在前、“偶数”在后。',
        ],
        tests=[
            t("1 到 4", "平方：[1, 4, 9, 16]\n偶数：[2, 4]", input="1 2 3 4\n"),
            t("包含负数和 0", "平方：[9, 4, 0, 25]\n偶数：[-2, 0]", input="-3 -2 0 5\n"),
            t("单个数字", "平方：[49]\n偶数：[]", input="7\n"),
            t("重复平方", "平方：[100, 100, 9]\n偶数：[10, -10]", input="10 -10 3\n"),
        ],
        needs_input=True,
    ),
    L(
        6, 8,
        "不可变的档案袋",
        "创建元组，并用拆包一次取出多个字段",
        2,
        ["元组", "拆包"],
        lesson=r"""
        ## 不可变的元组，一次拆开

        元组用圆括号 `( )` 表示，元素之间用逗号分隔。它和列表很像，但创建后不能修改：

        ```python
        coords = (3, 7)
        print(coords[0])    # 3
        print(coords[1])    # 7
        ```

        元组最常见的用法之一是**拆包**：把多个值一次赋给多个变量：

        ```python
        point = (8, 5)
        x, y = point
        print(x, y)         # 8 5
        ```

        - `tuple(列表)` 可以把列表转成元组。
        - 拆包时，左边的变量个数必须和右边的元素个数一致。
        - 元组不可变，不能写 `point[0] = 9`。
        """,
        task=r"""
        请读入一行，包含 5 个字段：姓名、城市、爱好、年龄、昵称，字段之间用一个空格分隔。姓名、城市、爱好、昵称都不含空格，年龄是整数。

        请先把这 5 项存成元组，再用拆包分别取出，输出五行：

        ```text
        姓名：<姓名>
        城市：<城市>
        爱好：<爱好>
        明年年龄：<年龄 + 1>
        昵称：<昵称>
        ```

        例如输入 `小满 杭州 阅读 16 满满`，应输出：

        ```text
        姓名：小满
        城市：杭州
        爱好：阅读
        明年年龄：17
        昵称：满满
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        record = tuple(input().split())
        name, city, hobby, age_text, nickname = record
        age = int(age_text)
        print(f"姓名：{name}")
        print(f"城市：{city}")
        print(f"爱好：{hobby}")
        print(f"明年年龄：{age + 1}")
        print(f"昵称：{nickname}")
        """,
        hints=[
            '先把整行用 `split()` 拆开，再转成元组，然后用 5 个变量一次接住它。',
            '拆包写法：`name, city, hobby, age_text, nickname = record`；年龄现在是字符串，要用 `int(age_text)` 转成整数后才能加 1。',
            '输出顺序是姓名、城市、爱好、明年年龄、昵称；标签里的冒号是中文冒号；题目要求先创建元组再拆包；`input()` 不要加提示语。',
        ],
        tests=[
            t("小满的档案", "姓名：小满\n城市：杭州\n爱好：阅读\n明年年龄：17\n昵称：满满", input="小满 杭州 阅读 16 满满\n"),
            t("阿星的档案", "姓名：阿星\n城市：成都\n爱好：篮球\n明年年龄：21\n昵称：星星", input="阿星 成都 篮球 20 星星\n"),
            t("Milo 的档案", "姓名：Milo\n城市：London\n爱好：chess\n明年年龄：10\n昵称：M", input="Milo London chess 9 M\n"),
        ],
        needs_input=True,
    ),
    L(
        6, 9,
        "货架方阵",
        "用嵌套列表表示 3×3 矩阵并访问其中的元素",
        3,
        ["嵌套列表", "矩阵", "双重索引"],
        lesson=r"""
        ## 列表里还能放列表

        嵌套列表就是“列表中的元素也是列表”，常用来表示矩阵或表格：

        ```python
        grid = [[17, 23], [31, 42]]
        print(grid[0])       # [17, 23]
        print(grid[1][0])    # 31
        print(len(grid))     # 2
        ```

        - `grid[行][列]` 先取出一行，再从这一行取出某一列。
        - 遍历嵌套列表可以用双重循环：外层取每一行，内层取这一行里的每个元素。
        - 读取多行矩阵时，可以每行做一次 `split()` 和转换，再把结果放进外层列表。
        """,
        task=r"""
        请读入 3 行，每行 3 个整数（用空格分隔），把它们存成嵌套列表（3×3 矩阵）。输出四行：

        ```text
        第1行之和：<第一行三个数的和>
        第2行之和：<第二行三个数的和>
        第3行之和：<第三行三个数的和>
        中心元素：<第 2 行第 2 列的整数>
        ```

        例如输入：

        ```text
        1 2 3
        4 5 6
        7 8 9
        ```

        应输出：

        ```text
        第1行之和：6
        第2行之和：15
        第3行之和：24
        中心元素：5
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        matrix = []
        for _ in range(3):
            matrix.append([int(x) for x in input().split()])
        for i in range(3):
            row_total = 0
            for value in matrix[i]:
                row_total += value
            print(f"第{i + 1}行之和：{row_total}")
        print(f"中心元素：{matrix[1][1]}")
        """,
        hints=[
            '用一个外层列表装 3 行，每一行是一个由 3 个整数组成的列表；每读一行都要拆分并转换。',
            '可以这样建矩阵：先写 `matrix = []`，循环 3 次，每次执行 `matrix.append([int(x) for x in input().split()])`。',
            '行和要用内层循环累加；中心元素是 `matrix[1][1]`；输出顺序是第 1 行和、第 2 行和、第 3 行和、中心元素；`input()` 不要加提示语。',
        ],
        tests=[
            t("1 到 9 方阵", "第1行之和：6\n第2行之和：15\n第3行之和：24\n中心元素：5", input="1 2 3\n4 5 6\n7 8 9\n"),
            t("含负数", "第1行之和：-6\n第2行之和：-15\n第3行之和：-24\n中心元素：-5", input="-1 -2 -3\n-4 -5 -6\n-7 -8 -9\n"),
            t("混合数字", "第1行之和：11\n第2行之和：6\n第3行之和：12\n中心元素：5", input="10 -2 3\n0 5 1\n4 4 4\n"),
            t("全为零", "第1行之和：0\n第2行之和：4\n第3行之和：0\n中心元素：4", input="0 0 0\n0 4 0\n0 0 0\n"),
        ],
        needs_input=True,
    ),
    L(
        6, 10,
        "成绩分析挑战",
        "综合运用列表、元组和循环完成成绩统计",
        3,
        ["列表", "元组", "循环", "综合"],
        lesson=r"""
        ## 综合题：先拆数据，再分步统计

        遇到多行数据时，先按行读入，再把每行拆成需要的字段：

        ```python
        note = "oak 7"
        item, count_text = note.split()
        count = int(count_text)
        print(item, count)   # oak 7
        ```

        需要找最大值时，可以先把第一个数当成最大值，再逐个比较更新：

        ```python
        numbers = [5, 2, 9]
        biggest = numbers[0]
        for number in numbers:
            if number > biggest:
                biggest = number
        print(biggest)   # 9
        ```

        - 把“读取数据”和“统计结果”分成两步，思路会更清楚。
        - 列表里可以保存元组，例如 `(商品, 数量)`，之后用 `for item, amount in rows:` 一项项拆开。
        - 保存“优秀名单”时，可以先建一个空列表，再用 `append()` 收集。
        """,
        task=r"""
        请读入成绩表：

        - 第一行：学生人数 n（1 ≤ n ≤ 100）
        - 接下来 n 行：每行一个姓名和一个整数分数，用空格分隔；姓名不含空格，分数在 0 到 100 之间。

        输出五行：

        ```text
        平均分：<所有分数的平均值，保留两位小数>
        最高分：<最高分>
        最低分：<最低分>
        及格人数：<分数 ≥ 60 的人数>
        优秀名单：<分数 ≥ 90 的姓名，按输入顺序用单个空格连接；没有则输出“无”>
        ```

        例如输入：

        ```text
        3
        小满 92
        阿星 58
        Lina 76
        ```

        应输出：

        ```text
        平均分：75.33
        最高分：92
        最低分：58
        及格人数：2
        优秀名单：小满
        ```

        注意“及格”按 ≥ 60 计算，“优秀”按 ≥ 90 计算；不要给 `input()` 加提示语。
        """,
        solution="""
        n = int(input())
        records = []
        for _ in range(n):
            name, score_text = input().split()
            records.append((name, int(score_text)))

        total = 0
        highest = records[0][1]
        lowest = records[0][1]
        pass_count = 0
        excellent = []
        for name, score in records:
            total += score
            if score > highest:
                highest = score
            if score < lowest:
                lowest = score
            if score >= 60:
                pass_count += 1
            if score >= 90:
                excellent.append(name)

        print(f"平均分：{total / n:.2f}")
        print(f"最高分：{highest}")
        print(f"最低分：{lowest}")
        print(f"及格人数：{pass_count}")
        if excellent:
            print("优秀名单：" + " ".join(excellent))
        else:
            print("优秀名单：无")
        """,
        hints=[
            '先把 n 行数据读出来，每行用 `split()` 拆成姓名和分数字符串；可以用列表保存 `(姓名, 分数)` 元组，并把分数转成整数。',
            '读取完后循环统计：总分、最高分、最低分、及格人数。最高分和最低分可以先设成第一人的分数，再逐个比较更新；优秀名单在循环里用 `append()` 收集。',
            '平均分用总分除以 n 并格式化为两位小数；优秀名单为空时输出“无”，否则用 `" ".join(...)` 连接；“及格”是 ≥60，“优秀”是 ≥90；输出顺序是平均分、最高分、最低分、及格人数、优秀名单。',
        ],
        tests=[
            t("样例成绩表", "平均分：75.33\n最高分：92\n最低分：58\n及格人数：2\n优秀名单：小满", input="3\n小满 92\n阿星 58\nLina 76\n"),
            t("有人优秀且有人不及格", "平均分：77.25\n最高分：100\n最低分：59\n及格人数：3\n优秀名单：Ada Bob", input="4\nAda 100\nBob 90\nCindy 59\nDan 60\n"),
            t("只有一名学生", "平均分：90.00\n最高分：90\n最低分：90\n及格人数：1\n优秀名单：Milo", input="1\nMilo 90\n"),
            t("无人优秀", "平均分：64.40\n最高分：88\n最低分：40\n及格人数：3\n优秀名单：无", input="5\nA 59\nB 60\nC 75\nD 40\nE 88\n"),
        ],
        needs_input=True,
    ),
]
