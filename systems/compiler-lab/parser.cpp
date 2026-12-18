#include <iostream>
#include <fstream>
#include <sstream>
#include <vector>
#include <unordered_map>
#include <unordered_set>
#include <stack>
#include <queue>
#include <string>

// 全局变量
std::string START;
std::unordered_set<std::string> VN, VT;
std::unordered_map<std::string, std::vector<std::vector<std::string>>> MAP;
std::unordered_map<std::string, std::string> oneLeftFirst;
std::unordered_map<std::string, std::unordered_set<std::string>> FIRST, FOLLOW;
std::vector<std::vector<std::string>> FORM;
std::unordered_map<std::string, std::string> preMap;

// 变量初始化
void init() {
    VN.clear();
    VT.clear();
    MAP.clear();
    FIRST.clear();
    FOLLOW.clear();
    oneLeftFirst.clear();
    preMap.clear();
}

// 从文件读文法
std::vector<std::string> readFile(const std::string& path) {
    std::cout << "从文件读入的文法为:" << std::endl;
    std::vector<std::string> result;
    std::ifstream file(path);
    if (file.is_open()) {
        std::string line;
        while (std::getline(file, line)) {
            std::cout << "\t" << line << std::endl;
            result.push_back(line);
        }
        file.close();
    } else {
        std::cerr << "无法打开文件" << std::endl;
    }
    return result;
}

// 符号分类
void identifyVnVt(const std::vector<std::string>& list) {
    START = list[0].substr(0, 1);

    for (const auto& oneline : list) {
        size_t pos = oneline.find("→");
        std::string left = oneline.substr(0, pos);
        VN.insert(left);

        std::vector<std::vector<std::string>> mapValue;
        std::vector<std::string> right;
        std::string rightPart = oneline.substr(pos + std::string("→").size());
        std::stringstream ss(rightPart);
        std::string token;
        while (std::getline(ss, token, '|')) {
            right.clear();
            for (size_t i = 0; i < token.length(); ++i) {
                if (i + 1 < token.length() && token[i + 1] == '\'') {
                    right.push_back(token.substr(i, 2));
                    ++i;
                } else {
                    right.push_back(token.substr(i, 1));
                }
            }
            for (const auto& symbol : right) {
                VT.insert(symbol);
            }
            mapValue.push_back(right);
        }
        MAP[left] = mapValue;
    }

    for (const auto& nonTerminal : VN) {
        VT.erase(nonTerminal);
    }

    std::cout << "\nVn集合:\t{";
    for (auto it = VN.begin(); it != VN.end(); ++it) {
        if (it != VN.begin()) std::cout << "、";
        std::cout << *it;
    }
    std::cout << "}" << std::endl;

    std::cout << "Vt集合:\t{";
    for (auto it = VT.begin(); it != VT.end(); ++it) {
        if (it != VT.begin()) std::cout << "、";
        std::cout << *it;
    }
    std::cout << "}" << std::endl;
}

// 消除直接左递归
void reformMap() {
    bool isReForm = false;
    std::unordered_set<std::string> keys;
    for (const auto& pair : MAP) {
        keys.insert(pair.first);
    }

    for (const auto& left : keys) {
        bool flag = false;
        std::vector<std::vector<std::string>> rightList = MAP[left];
        std::vector<std::string> oldRightCell;
        std::vector<std::vector<std::string>> newLeftNew;

        for (const auto& right : rightList) {
            if (right[0] == left) {
                std::vector<std::string> newRightCell;
                for (size_t i = 1; i < right.size(); ++i) {
                    newRightCell.push_back(right[i]);
                }
                flag = true;
                newRightCell.push_back(left + "\'");
                newLeftNew.push_back(newRightCell);
            } else {
                for (const auto& symbol : right) {
                    oldRightCell.push_back(symbol);
                }
                oldRightCell.push_back(left + "\'");
            }
        }

        if (flag) {
            isReForm = true;
            std::vector<std::string> nullSign = {"ε"};
            newLeftNew.push_back(nullSign);
            MAP[left + "\'"] = newLeftNew;
            VN.insert(left + "\'");
            VT.insert("ε");
            std::vector<std::vector<std::string>> newLeftOld;
            newLeftOld.push_back(oldRightCell);
            MAP[left] = newLeftOld;
        }
    }

    if (isReForm) {
        std::cout << "消除文法的左递归:" << std::endl;
        for (const auto& pair : MAP) {
            std::cout << "\t" << pair.first << "→";
            for (size_t i = 0; i < pair.second.size(); ++i) {
                for (const auto& symbol : pair.second[i]) {
                    std::cout << symbol;
                }
                if (i + 1 < pair.second.size()) {
                    std::cout << "|";
                }
            }
            std::cout << std::endl;
        }
    }
}

// 求每个非终结符号的FIRST集合 和 分解单个产生式的FIRST集合
void findFirst() {
    std::cout << "\nFIRST集合:" << std::endl;
    for (const auto& nonTerminal : VN) {
        std::unordered_set<std::string> firstCell;
        std::vector<std::vector<std::string>> list = MAP[nonTerminal];
        for (const auto& right : list) {
            std::unordered_set<std::string> firstCellOne;
            std::string oneLeft;
            for (const auto& symbol : right) {
                oneLeft += symbol;
            }
            if (VT.find(right[0]) != VT.end()) {
                firstCell.insert(right[0]);
                firstCellOne.insert(right[0]);
                oneLeftFirst[nonTerminal + "$" + right[0]] = nonTerminal + "→" + oneLeft;
            } else {
                std::vector<bool> isVn(right.size(), false);
                isVn[0] = true;
                size_t p = 0;
                while (isVn[p]) {
                    if (VT.find(right[p]) != VT.end()) {
                        firstCell.insert(right[p]);
                        firstCellOne.insert(right[p]);
                        oneLeftFirst[nonTerminal + "$" + right[p]] = nonTerminal + "→" + oneLeft;
                        break;
                    }
                    std::string vnGo = right[p];
                    std::stack<std::string> stack;
                    stack.push(vnGo);
                    while (!stack.empty()) {
                        std::string top = stack.top();
                        stack.pop();
                        std::vector<std::vector<std::string>> listGo = MAP[top];
                        for (const auto& listGoCell : listGo) {
                            if (VT.find(listGoCell[0]) != VT.end()) {
                                if (listGoCell[0] == "ε") {
                                    if (nonTerminal != START) {
                                        firstCell.insert("ε");
                                        firstCellOne.insert("ε");
                                        oneLeftFirst[nonTerminal + "$ε"] = nonTerminal + "→" + oneLeft;
                                    }
                                    if (p + 1 < isVn.size()) {
                                        isVn[p + 1] = true;
                                    }
                                } else {
                                    firstCell.insert(listGoCell[0]);
                                    firstCellOne.insert(listGoCell[0]);
                                    oneLeftFirst[nonTerminal + "$" + listGoCell[0]] = nonTerminal + "→" + oneLeft;
                                }
                            } else {
                                stack.push(listGoCell[0]);
                            }
                        }
                    }
                    ++p;
                    if (p >= isVn.size()) {
                        break;
                    }
                }
            }
            FIRST[nonTerminal + "→" + oneLeft] = firstCellOne;
        }
        FIRST[nonTerminal] = firstCell;
        std::cout << "\tFIRST(" << nonTerminal << ")={";
        for (auto it = firstCell.begin(); it != firstCell.end(); ++it) {
            if (it != firstCell.begin()) std::cout << "、";
            std::cout << *it;
        }
        std::cout << "}" << std::endl;
    }
}

// 求每个非终结符号的FLLOW集合
void findFollow() {
    std::cout << "\nFOLLOW集合:" << std::endl;
    std::unordered_map<std::string, std::unordered_set<std::string>> keyFollow;
    std::vector<std::unordered_map<std::string, std::string>> vn_VnList;
    std::unordered_set<std::string> vn_VnListLeft, vn_VnListRight;

    keyFollow[START].insert("#");

    for (const auto& nonTerminal : VN) {
        std::vector<std::vector<std::string>> list = MAP[nonTerminal];
        for (const auto& right : list) {
            for (size_t j = 1; j < right.size(); ++j) {
                if (VT.find(right[j]) != VT.end()) {
                    keyFollow[right[j - 1]].insert(right[j]);
                }
            }
            for (size_t j = 0; j < right.size() - 1; ++j) {
                if (VN.find(right[j]) != VN.end() && VN.find(right[j + 1]) != VN.end()) {
                    std::unordered_set<std::string> firstSet = FIRST[right[j + 1]];
                    firstSet.erase("ε");
                    keyFollow[right[j]].insert(firstSet.begin(), firstSet.end());
                }
            }
            for (size_t j = 0; j < right.size(); ++j) {
                if (VN.find(right[j]) != VN.end() && right[j] != nonTerminal) {
                    bool isAllNull = false;
                    if (j + 1 < right.size()) {
                        isAllNull = true;
                        for (size_t k = j + 1; k < right.size(); ++k) {
                            if (FIRST.find(right[k]) == FIRST.end() || FIRST[right[k]].find("ε") == FIRST[right[k]].end()) {
                                isAllNull = false;
                                break;
                            }
                        }
                    } else {
                        isAllNull = true;
                    }
                    if (isAllNull) {
                        vn_VnListLeft.insert(nonTerminal);
                        vn_VnListRight.insert(right[j]);
                        bool isHaveAdd = false;
                        for (auto& vn_VnListCell : vn_VnList) {
                            if (vn_VnListCell.find(nonTerminal) == vn_VnListCell.end()) {
                                vn_VnListCell[nonTerminal] = right[j];
                                isHaveAdd = true;
                                break;
                            } else {
                                if (vn_VnListCell[nonTerminal] == right[j]) {
                                    isHaveAdd = true;
                                    break;
                                }
                            }
                        }
                        if (!isHaveAdd) {
                            std::unordered_map<std::string, std::string> vn_Vn;
                            vn_Vn[nonTerminal] = right[j];
                            vn_VnList.push_back(vn_Vn);
                        }
                    }
                }
            }
        }
    }

    vn_VnListLeft.erase(vn_VnListRight.begin(), vn_VnListRight.end());
    std::queue<std::string> keyQueue;
    for (const auto& key : vn_VnListLeft) {
        keyQueue.push(key);
    }

    while (!keyQueue.empty()) {
        std::string keyLeft = keyQueue.front();
        keyQueue.pop();
        for (auto& vn_VnListCell : vn_VnList) {
            if (vn_VnListCell.find(keyLeft) != vn_VnListCell.end()) {
                std::string keyRight = vn_VnListCell[keyLeft];
                keyFollow[keyRight].insert(keyFollow[keyLeft].begin(), keyFollow[keyLeft].end());
                keyQueue.push(keyRight);
                vn_VnListCell.erase(keyLeft);
            }
        }
    }

    FOLLOW = keyFollow;
    for (const auto& pair : keyFollow) {
        std::cout << "\tFOLLOW(" << pair.first << ")={";
        for (auto it = pair.second.begin(); it != pair.second.end(); ++it) {
            if (it != pair.second.begin()) std::cout << "、";
            std::cout << *it;
        }
        std::cout << "}" << std::endl;
    }
}

// 判断是否是LL(1)文法
bool isLL1() {
    std::cout << "\n正在判断是否是LL(1)文法...." << std::endl;
    bool flag = true;
    for (const auto& nonTerminal : VN) {
        std::vector<std::vector<std::string>> list = MAP[nonTerminal];
        if (list.size() > 1) {
            for (size_t i = 0; i < list.size(); ++i) {
                std::string aLeft;
                for (const auto& symbol : list[i]) {
                    aLeft += symbol;
                }
                for (size_t j = i + 1; j < list.size(); ++j) {
                    std::string bLeft;
                    for (const auto& symbol : list[j]) {
                        bLeft += symbol;
                    }
                    if (aLeft == "ε" || bLeft == "ε") {
                        std::unordered_set<std::string> retainSet = FIRST[nonTerminal];
                        if (FOLLOW.find(nonTerminal) != FOLLOW.end()) {
                            for (const auto& symbol : FOLLOW[nonTerminal]) {
                                if (retainSet.find(symbol) != retainSet.end()) {
                                    flag = false;
                                    std::cout << "\tFIRST(" << nonTerminal << ") ∩ FOLLOW(" << nonTerminal << ") = {" << symbol << "}" << std::endl;
                                    break;
                                }
                            }
                        }
                        if (flag) {
                            std::cout << "\tFIRST(" << nonTerminal << ") ∩ FOLLOW(" << nonTerminal << ") = φ" << std::endl;
                        }
                    } else {
                        std::unordered_set<std::string> retainSet = FIRST[nonTerminal + "→" + aLeft];
                        std::unordered_set<std::string> firstB = FIRST[nonTerminal + "→" + bLeft];
                        for (const auto& symbol : firstB) {
                            if (retainSet.find(symbol) != retainSet.end()) {
                                flag = false;
                                std::cout << "\tFIRST(" << aLeft << ") ∩ FIRST(" << bLeft << ") = {" << symbol << "}" << std::endl;
                                break;
                            }
                        }
                        if (flag) {
                            std::cout << "\tFIRST(" << aLeft << ") ∩ FIRST(" << bLeft << ") = φ" << std::endl;
                        }
                    }
                }
            }
        }
    }
    if (flag) {
        std::cout << "\t是LL(1)文法,继续分析!" << std::endl;
    } else {
        std::cout << "\t不是LL(1)文法,退出分析!" << std::endl;
    }
    return flag;
}


// 构建预测分析表
void preForm() {
    std::unordered_set<std::string> vtSet = VT;
    vtSet.erase("ε");
    std::vector<std::string> vtList(vtSet.begin(), vtSet.end());
    vtList.push_back("#"); // 加入结束符号

    // 初始化表头
    FORM.push_back({"非终结符\\终结符"});
    FORM[0].insert(FORM[0].end(), vtList.begin(), vtList.end());

    // 填充预测分析表
    for (const auto& nonTerminal : VN) {
        std::vector<std::string> row;
        row.push_back(nonTerminal);
        for (const auto& terminal : vtList) {
            bool found = false;
            // 查找FIRST集合包含终结符的产生式
            for (const auto& right : MAP[nonTerminal]) {
                std::string key = nonTerminal + "→";
                for (const auto& s : right) key += s;

                if (FIRST[key].count(terminal)) {
                    std::string production = nonTerminal + "→";
                    for (const auto& s : right) production += s;
                    row.push_back(production);
                    preMap[nonTerminal + "," + terminal] = production;
                    found = true;
                    break;
                } else if (FIRST[key].count("ε")) {
                    // 检查FOLLOW集是否包含该终结符
                    if (FOLLOW[nonTerminal].count(terminal)) {
                        row.push_back(nonTerminal + "→ε");
                        preMap[nonTerminal + "," + terminal] = nonTerminal + "→ε";
                        found = true;
                        break;
                    }
                }
            }
            if (!found) row.push_back(""); // 空白项
        }
        FORM.push_back(row);
    }
}
// 打印推导过程
void printAutoPre(const std::string& input) {
    std::stack<std::string> analysisStack;
    analysisStack.push("#");
    analysisStack.push(START);

    std::queue<std::string> inputQueue;
    std::stringstream ss(input);
    std::string token;
    while (ss >> token) inputQueue.push(token);
    inputQueue.push("#");

    std::cout << "\n推导过程:" << std::endl;
    std::cout << "步骤\t分析栈\t剩余输入\t推导式\n";
    int step = 1;

    while (!analysisStack.empty()) {
        std::string stackTop = analysisStack.top();
        std::string frontInput = inputQueue.front();

        // 打印当前状态
        std::cout << step++ << "\t";
        std::stack<std::string> temp = analysisStack;
        while (!temp.empty()) {
            std::cout << temp.top();
            temp.pop();
        }
        std::cout << "\t";
        std::queue<std::string> tempQ = inputQueue;
        while (!tempQ.empty()) {
            std::cout << tempQ.front();
            tempQ.pop();
        }
        std::cout << "\t";

        // 处理终结符匹配
        if (VT.count(stackTop) || stackTop == "#") {
            if (stackTop == frontInput) {
                analysisStack.pop();
                inputQueue.pop();
                std::cout << "匹配 '" << stackTop << "'";
            } else {
                std::cerr << "\n错误：栈顶符号 " << stackTop << " 与输入 " << frontInput << " 不匹配!";
                return;
            }
        } else {
            // 查找预测分析表
            std::string key = stackTop + "," + frontInput;
            if (preMap.count(key)) {
                std::string production = preMap[key];
                std::cout << production;
                analysisStack.pop();

                // 反向压栈产生式右侧符号
                size_t arrowPos = production.find("→");
                std::string rightPart = production.substr(arrowPos + std::string("→").size());
                if (rightPart != "ε") {
                    for (int i = rightPart.length() - 1; i >= 0; --i) {
                        std::string symbol(1, rightPart[i]);
                        analysisStack.push(symbol);
                    }
                }
            } else {
                std::cerr << "\n错误：未找到 " << key << " 的产生式!";
                return;
            }
        }
        std::cout << std::endl;
    }
    std::cout << "分析成功！" << std::endl;
}

int main() {
    init();
    auto grammar = readFile("grammar2.txt");
    if (grammar.empty()) return 1;
    identifyVnVt(grammar);
    reformMap();
    findFirst();
    findFollow();
    if (isLL1()) {
        preForm();
        printAutoPre("a a c b d"); // 注意输入需用空格分隔符号
    }
    return 0;
}
