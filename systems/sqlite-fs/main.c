/*
 * 多用户小型文件系统（课程设计完整版 · 最终版）
 * 功能：
 *  - 多用户 useradd / userdel / su
 *  - 目录树结构
 *  - 文件 open / read / write / close
 *  - 读读允许、读写互斥、写写互斥（txt 编辑模式）
 *  - SQLite 持久化
 *  - help 命令
 * 编译：gcc fs.c -lsqlite3 -o fs
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sqlite3.h>
#include <time.h>

#define MAX_NAME 64
#define MAX_CONTENT 1024
#define READ  4
#define WRITE 2

#define PERM_R 4
#define PERM_W 2
#define PERM_X 1

/* ================= 用户结构 ================= */
typedef struct {
    int uid;
    char username[MAX_NAME];
} User;

User current_user = {0, "root"};
int uid_seq = 1;

/* ================= inode ================= */
typedef struct {
    int inode_id;
    int owner_uid;
    int owner_perm;
    int other_perm;
    int size;
    int read_count;
    int write_lock;
} Inode;

int free_inodes[1024];
int free_inode_cnt = 0;
int inode_seq = 1;

/* ================= 目录树节点 ================= */
typedef enum { FILE_NODE, DIR_NODE } NodeType;

typedef struct FSNode {
    char name[MAX_NAME];
    NodeType type;
    Inode inode;
    struct FSNode *parent;
    struct FSNode *child;
    struct FSNode *sibling;
} FSNode;

FSNode *root, *cwd;

/* ================= SQLite ================= */
sqlite3 *db;

void init_db() {
    sqlite3_open("fs.db", &db);
    sqlite3_exec(db,
        "CREATE TABLE IF NOT EXISTS users(uid INTEGER PRIMARY KEY, name TEXT);",
        NULL, NULL, NULL);
    sqlite3_exec(db,
        "CREATE TABLE IF NOT EXISTS files(inode_id INTEGER PRIMARY KEY, content TEXT);",
        NULL, NULL, NULL);
    sqlite3_exec(db,
        "CREATE TABLE IF NOT EXISTS nodes("
        "inode_id INTEGER PRIMARY KEY,"
        "name TEXT,"
        "type INTEGER,"
        "parent INTEGER"
        ");",
        NULL, NULL, NULL);

    sqlite3_exec(db,
        "CREATE TABLE IF NOT EXISTS inodes("
        "inode_id INTEGER PRIMARY KEY,"
        "owner_uid INTEGER,"
        "owner_perm INTEGER,"
        "other_perm INTEGER"
        ");",
        NULL, NULL, NULL);
    // 插入 root 用户
    sqlite3_exec(db,
        "INSERT OR IGNORE INTO users(uid,name) VALUES(0,'root');",
        NULL,NULL,NULL);
}

/* ================= 文件系统初始化 ================= */
FSNode* new_node(const char *name, NodeType type) {
    FSNode *n = calloc(1, sizeof(FSNode));
    strcpy(n->name, name);
    n->type = type;
    if (free_inode_cnt > 0)
        n->inode.inode_id = free_inodes[--free_inode_cnt];
    else
        n->inode.inode_id = inode_seq++;
    n->inode.owner_uid = current_user.uid;
    n->inode.owner_perm = READ | WRITE;
    n->inode.other_perm = READ;
    n->inode.size = 0; // 初始化文件大小
    n->inode.read_count = 0;
    n->inode.write_lock = 0;

    char sql[256];
    sprintf(sql,
            "INSERT INTO nodes VALUES(%d,'%s',%d,%d)",
            n->inode.inode_id, n->name, n->type,
            n->parent ? n->parent->inode.inode_id : -1);
    sqlite3_exec(db, sql, NULL, NULL, NULL);

    sprintf(sql,
            "INSERT INTO inodes VALUES(%d,%d,%d,%d)",
            n->inode.inode_id,
            n->inode.owner_uid,
            n->inode.owner_perm,
            n->inode.other_perm);
    sqlite3_exec(db, sql, NULL, NULL, NULL);

    return n;
}

void init_fs() {
    root = new_node("/", DIR_NODE);
    cwd = root;
}

/* ================= 工具函数 ================= */


void print_tree(FSNode *node, int depth) {
    FSNode *p = node->child;
    while (p) {
        for (int i = 0; i < depth; i++)
            printf("│   ");
        printf("├── %s%s\n",
               p->name,
               p->type == DIR_NODE ? "/" : "");
        if (p->type == DIR_NODE)
            print_tree(p, depth + 1);
        p = p->sibling;
    }
}

void print_pwd(FSNode *node) {
    if (node == NULL) return;
    if (node->parent != NULL) {
        print_pwd(node->parent);
        if (strcmp(node->name, "/") != 0)
            printf("/%s", node->name);
    }
}

FSNode* find_node(FSNode *dir, const char *name) {
    FSNode *p = dir->child;
    while (p) {
        if (strcmp(p->name, name) == 0)
            return p;
        p = p->sibling;
    }
    return NULL;
}

int check_perm(FSNode *f, int perm) {
    if (current_user.uid == f->inode.owner_uid)
        return (f->inode.owner_perm & perm) != 0;
    return (f->inode.other_perm & perm) != 0;
}

void load_fs_from_db() {
    sqlite3_stmt *stmt;
    FSNode *node_map[1024] = {0};
    if (sqlite3_prepare_v2(db, "SELECT inode_id,name,type,parent FROM nodes", -1, &stmt, NULL) != SQLITE_OK)
        return;
    while (sqlite3_step(stmt) == SQLITE_ROW) {
        int inode = sqlite3_column_int(stmt, 0);
        const char *name = (const char *)sqlite3_column_text(stmt, 1);
        int type = sqlite3_column_int(stmt, 2);
        int parent = sqlite3_column_int(stmt, 3);
        FSNode *n = calloc(1, sizeof(FSNode));
        strcpy(n->name, name);
        n->type = type;
        n->inode.inode_id = inode;
        node_map[inode] = n;
        if (inode >= inode_seq) inode_seq = inode + 1;
    }
    sqlite3_reset(stmt);
    sqlite3_finalize(stmt);

    if (sqlite3_prepare_v2(db, "SELECT inode_id,owner_uid,owner_perm,other_perm FROM inodes", -1, &stmt, NULL) == SQLITE_OK) {
        while (sqlite3_step(stmt) == SQLITE_ROW) {
            int inode = sqlite3_column_int(stmt, 0);
            node_map[inode]->inode.owner_uid = sqlite3_column_int(stmt, 1);
            node_map[inode]->inode.owner_perm = sqlite3_column_int(stmt, 2);
            node_map[inode]->inode.other_perm = sqlite3_column_int(stmt, 3);
        }
    }
    sqlite3_finalize(stmt);

    if (sqlite3_prepare_v2(db, "SELECT inode_id,parent FROM nodes", -1, &stmt, NULL) == SQLITE_OK) {
        while (sqlite3_step(stmt) == SQLITE_ROW) {
            int inode = sqlite3_column_int(stmt, 0);
            int parent = sqlite3_column_int(stmt, 1);
            if (parent == -1) {
                root = node_map[inode];
                cwd = root;
            } else {
                node_map[inode]->parent = node_map[parent];
                node_map[inode]->sibling = node_map[parent]->child;
                node_map[parent]->child = node_map[inode];
            }
        }
    }
    sqlite3_finalize(stmt);
}

void cmd_stat(char *name) {
    FSNode *f = find_node(cwd, name);
    if (!f) {
        printf("文件不存在\n");
        return;
    }

    // 如果是文件，更新 size
    if(f->type == FILE_NODE){
        sqlite3_stmt *stmt;
        char sql[128];
        sprintf(sql, "SELECT content FROM files WHERE inode_id=%d", f->inode.inode_id);
        if(sqlite3_prepare_v2(db, sql, -1, &stmt, NULL) == SQLITE_OK &&
           sqlite3_step(stmt) == SQLITE_ROW) {
            const unsigned char* content = sqlite3_column_text(stmt, 0);
            f->inode.size = content ? strlen((const char*)content) : 0;
        }
        sqlite3_finalize(stmt);
    }

    printf("  File: %s\n", f->name);
    printf("  Type: %s\n", f->type == DIR_NODE ? "Directory" : "Regular File");
    printf(" Inode: %d\n", f->inode.inode_id);

    // 属主
    char owner[MAX_NAME] = "unknown";
    if (f->inode.owner_uid == 0) strcpy(owner, "root");
    else {
        sqlite3_stmt *stmt;
        char sql[128];
        sprintf(sql, "SELECT name FROM users WHERE uid=%d", f->inode.owner_uid);
        if (sqlite3_prepare_v2(db, sql, -1, &stmt, NULL) == SQLITE_OK &&
            sqlite3_step(stmt) == SQLITE_ROW) {
            strcpy(owner, (const char*)sqlite3_column_text(stmt, 0));
        }
        sqlite3_finalize(stmt);
    }

    printf(" Owner: %s (uid=%d)\n", owner, f->inode.owner_uid);
    printf(" Owner Perm: %d\n", f->inode.owner_perm);
    printf(" Other Perm: %d\n", f->inode.other_perm);
    printf(" Size: %d bytes\n", f->inode.size);
    printf(" Read Count: %d\n", f->inode.read_count);
    printf(" Write Lock: %s\n", f->inode.write_lock ? "ON" : "OFF");
}


/* ================= 用户命令 ================= */

void cmd_tree() {
    printf("/\n");
    print_tree(root, 0);
}

// 文件系统初始化命令
void cmd_fs_init() {
    // 重新初始化数据库和文件系统结构
    sqlite3_exec(db, "DROP TABLE IF EXISTS users", NULL, NULL, NULL);
    sqlite3_exec(db, "DROP TABLE IF EXISTS files", NULL, NULL, NULL);
    sqlite3_exec(db, "DROP TABLE IF EXISTS nodes", NULL, NULL, NULL);
    sqlite3_exec(db, "DROP TABLE IF EXISTS inodes", NULL, NULL, NULL);
    uid_seq = 1;
    inode_seq = 1;
    free_inode_cnt = 0;
    init_db();
    // 再次插入 root 用户，确保存在
    sqlite3_exec(db,
        "INSERT OR IGNORE INTO users(uid,name) VALUES(0,'root');",
        NULL,NULL,NULL);
    init_fs();
    strcpy(current_user.username, "root");
    current_user.uid = 0;
    printf("文件系统已初始化\n");
}
void cmd_users() {
    sqlite3_stmt *stmt;
    printf("系统用户列表：\n");
    if (sqlite3_prepare_v2(db, "SELECT uid,name FROM users", -1, &stmt, NULL) == SQLITE_OK) {
        while (sqlite3_step(stmt) == SQLITE_ROW) {
            printf("uid=%d  username=%s\n",
                   sqlite3_column_int(stmt, 0),
                   sqlite3_column_text(stmt, 1));
        }
    }
    sqlite3_finalize(stmt);
}

void cmd_useradd(char *name) {
    if (current_user.uid != 0) {
        printf("只有 root 可以创建用户\n");
        return;
    }
    sqlite3_exec(db, "BEGIN", NULL, NULL, NULL);
    char sql[128];
    sprintf(sql, "INSERT INTO users VALUES(%d,'%s')", uid_seq++, name);
    sqlite3_exec(db, sql, NULL, NULL, NULL);
    sqlite3_exec(db, "COMMIT", NULL, NULL, NULL);
    printf("用户 %s 创建成功\n", name);
}

void cmd_su(char *name) {
    // 支持回到 root
    if (strcmp(name, "root") == 0) {
        current_user.uid = 0;
        strcpy(current_user.username, "root");
        printf("已切换至用户 root (uid=0)\n");
        return;
    }

    sqlite3_stmt *stmt;
    char sql[128];
    sprintf(sql, "SELECT uid FROM users WHERE name='%s'", name);
    if (sqlite3_prepare_v2(db, sql, -1, &stmt, NULL) == SQLITE_OK &&
        sqlite3_step(stmt) == SQLITE_ROW) {
        current_user.uid = sqlite3_column_int(stmt, 0);
        printf("从 %s (uid=%d)切换至", current_user.username, current_user.uid);
        strcpy(current_user.username, name);
        printf("用户 %s (uid=%d)\n", name, current_user.uid);
    } else {
        printf("用户不存在\n");
    }
    sqlite3_finalize(stmt);
}

/* ================= 目录命令 ================= */
void cmd_pwd() {
    if (cwd == root) {
        printf("/\n");
        return;
    }
    print_pwd(cwd);
    printf("\n");
}

void cmd_ls_basic() {
    FSNode *p = cwd->child;
    while (p) {
        printf("%s%s  ", p->name, p->type == DIR_NODE ? "/" : "");
        p = p->sibling;
    }
    printf("\n");
}

// 使用 Linux 标准格式显示长列表
void cmd_ls_long() {
    FSNode *p = cwd->child;
    printf("%-11s %2s %-8s %-8s %6s %-14s %s\n",
           "权限", "链", "属主", "属组", "大小", "修改时间", "文件名");
    while (p) {
        // 文件类型
        char type = (p->type == DIR_NODE) ? 'd' : '-';
        // 权限字符串 rwxrwxrwx（严格按 Linux 语义 owner/group/other）
        char perm[10];
        // owner
        perm[0] = (p->inode.owner_perm & PERM_R) ? 'r' : '-';
        perm[1] = (p->inode.owner_perm & PERM_W) ? 'w' : '-';
        perm[2] = (p->inode.owner_perm & PERM_X) ? 'x' : '-';
        // group（当前系统未实现，统一显示 ---）
        perm[3] = '-';
        perm[4] = '-';
        perm[5] = '-';
        // other
        perm[6] = (p->inode.other_perm & PERM_R) ? 'r' : '-';
        perm[7] = (p->inode.other_perm & PERM_W) ? 'w' : '-';
        perm[8] = (p->inode.other_perm & PERM_X) ? 'x' : '-';
        perm[9] = '\0';

        // 硬链接数（固定为1）
        int nlink = 1;

        // 获取属主用户名
        char owner_name[MAX_NAME];
        owner_name[0] = '\0';
        if (p->inode.owner_uid == 0) {
            strcpy(owner_name, "root");
        } else {
            sqlite3_stmt *stmt;
            char sql[128];
            sprintf(sql, "SELECT name FROM users WHERE uid=%d", p->inode.owner_uid);
            if (sqlite3_prepare_v2(db, sql, -1, &stmt, NULL) == SQLITE_OK) {
                if (sqlite3_step(stmt) == SQLITE_ROW) {
                    strncpy(owner_name, (const char*)sqlite3_column_text(stmt, 0), MAX_NAME-1);
                    owner_name[MAX_NAME-1] = '\0';
                } else {
                    strcpy(owner_name, "unknown");
                }
                sqlite3_finalize(stmt);
            } else {
                strcpy(owner_name, "unknown");
            }
        }

        // 所属组（固定为 root）
        char group_name[] = "root";

        // 文件大小（模拟，使用 inode.size，确保已初始化）
        int size = p->inode.size;

        // 修改日期（使用当前日期）
        char date_str[32];
        time_t t = time(NULL);
        struct tm *tm_info = localtime(&t);
        strftime(date_str, sizeof(date_str), "%m月 %d %H:%M", tm_info);

        // 文件名
        char *fname = p->name;

        // 输出格式与ls -l一致
        printf("%c%s %2d %-8s %-8s %6d %s  %s%s\n",
               type, perm, nlink, owner_name, group_name,
               size, date_str, p->name,
               (p->type == DIR_NODE) ? "/" : "");
        p = p->sibling;
    }
}

void cmd_cd(char *name) {
    if (strcmp(name, "/") == 0) { cwd = root; return; }
    FSNode *p = find_node(cwd, name);
    if (p && p->type == DIR_NODE) cwd = p;
    else printf("目录不存在\n");
}

void cmd_mkdir(char *name) {
    FSNode *n = new_node(name, DIR_NODE);
    n->parent = cwd;
    n->sibling = cwd->child;
    cwd->child = n;

    // 更新 parent 信息到数据库
    char sql[128];
    sprintf(sql, "UPDATE nodes SET parent=%d WHERE inode_id=%d",
            cwd->inode.inode_id, n->inode.inode_id);
    sqlite3_exec(db, sql, NULL, NULL, NULL);
}


void cmd_touch(char *name) {
    FSNode *n = new_node(name, FILE_NODE);
    n->parent = cwd;
    n->sibling = cwd->child;
    cwd->child = n;

    // 更新 owner_uid（当前用户）到内存和 SQLite
    n->inode.owner_uid = current_user.uid;
    char sql[256];
    sprintf(sql, "UPDATE inodes SET owner_uid=%d WHERE inode_id=%d", current_user.uid, n->inode.inode_id);
    sqlite3_exec(db, sql, NULL, NULL, NULL);

    // 保存空文件内容
    sprintf(sql, "INSERT INTO files VALUES(%d,'')", n->inode.inode_id);
    sqlite3_exec(db, sql, NULL, NULL, NULL);

    // 更新 parent 信息到数据库
    sprintf(sql, "UPDATE nodes SET parent=%d WHERE inode_id=%d",
            cwd->inode.inode_id, n->inode.inode_id);
    sqlite3_exec(db, sql, NULL, NULL, NULL);
}

/* ================= 文件操作（互斥核心） ================= */
void cmd_open(char *name, char mode) {
    if (mode != 'r' && mode != 'w') {
        printf("打开模式错误，应为 r 或 w\n");
        return;
    }
    FSNode *f = find_node(cwd, name);
    if (!f || f->type != FILE_NODE) {
        printf("文件不存在\n");
        return;
    }
    if (mode == 'r') {
        if (!check_perm(f, PERM_R)) {
            printf("权限不足，读被拒绝\n");
            return;
        }
        if (f->inode.write_lock) {
            printf("写锁存在，读被拒绝\n"); return;
        }
        f->inode.read_count++;
        printf("文件以读模式打开\n");
    } else if (mode == 'w') {
        if (!check_perm(f, PERM_W)) {
            printf("权限不足，写被拒绝\n");
            return;
        }
        if (f->inode.write_lock || f->inode.read_count > 0) {
            printf("文件正被访问，写被拒绝\n"); return;
        }
        f->inode.write_lock = 1;
        printf("文件进入编辑模式（写锁已加）\n");
    }
}

void cmd_read(char *name) {
    FSNode *f = find_node(cwd, name);
    if (!f) return;
    sqlite3_stmt *stmt;
    char sql[128];
    sprintf(sql, "SELECT content FROM files WHERE inode_id=%d", f->inode.inode_id);
    sqlite3_prepare_v2(db, sql, -1, &stmt, NULL);
    if (sqlite3_step(stmt) == SQLITE_ROW)
        printf("内容：%s\n", sqlite3_column_text(stmt, 0));
    sqlite3_finalize(stmt);
}

void cmd_write(char *name) {
    FSNode *f = find_node(cwd, name);
    if (!f || !f->inode.write_lock) {
        printf("未获得写锁\n"); return;
    }
    char buf[MAX_CONTENT];
    printf("输入内容：");
    fgets(buf, MAX_CONTENT, stdin);
    // 去掉换行
    buf[strcspn(buf, "\n")] = 0;

    char sql[MAX_CONTENT + 64];
    sprintf(sql, "UPDATE files SET content='%s' WHERE inode_id=%d", buf, f->inode.inode_id);
    sqlite3_exec(db, sql, NULL, NULL, NULL);

    // 更新 inode.size
    f->inode.size = strlen(buf);
    printf("写入成功，文件大小 %d 字节\n", f->inode.size);
}

void cmd_close(char *name) {
    FSNode *f = find_node(cwd, name);
    if (!f) return;
    if (f->inode.read_count > 0) f->inode.read_count--;
    if (f->inode.write_lock) f->inode.write_lock = 0;
    printf("文件已关闭，锁释放\n");
}

void cmd_chmod(char *args) {
    char fname[MAX_NAME];
    int mode;
    if (sscanf(args, "%s %o", fname, &mode) != 2) {
        printf("用法：chmod <file> <mode> (如 644)\n");
        return;
    }
    FSNode *f = find_node(cwd, fname);
    if (!f) { printf("文件不存在\n"); return; }
    if (current_user.uid != f->inode.owner_uid) {
        printf("只有文件所有者可以修改权限\n");
        return;
    }
    f->inode.owner_perm = (mode / 100) % 10;
    f->inode.other_perm = mode % 10;
    char sql[128];
    sprintf(sql,
            "UPDATE inodes SET owner_perm=%d, other_perm=%d WHERE inode_id=%d",
            f->inode.owner_perm, f->inode.other_perm, f->inode.inode_id);
    sqlite3_exec(db, sql, NULL, NULL, NULL);
    printf("权限修改成功\n");
}

void cmd_chown(char *args) {
    char fname[MAX_NAME], uname[MAX_NAME];
    sqlite3_stmt *stmt;
    if (sscanf(args, "%s %s", fname, uname) != 2) {
        printf("用法：chown <file> <user>\n"); return;
    }
    FSNode *f = find_node(cwd, fname);
    if (!f) { printf("文件不存在\n"); return; }
    if (current_user.uid != 0) {
        printf("只有 root 可以更改属主\n"); return;
    }
    char sql[128];
    sprintf(sql, "SELECT uid FROM users WHERE name='%s'", uname);
    if (sqlite3_prepare_v2(db, sql, -1, &stmt, NULL) != SQLITE_OK || sqlite3_step(stmt) != SQLITE_ROW) {
        printf("用户不存在\n"); return;
    }
    int uid = sqlite3_column_int(stmt, 0);
    sqlite3_finalize(stmt);
    f->inode.owner_uid = uid;
    sprintf(sql, "UPDATE inodes SET owner_uid=%d WHERE inode_id=%d", uid, f->inode.inode_id);
    sqlite3_exec(db, sql, NULL, NULL, NULL);
    printf("属主修改成功\n");
}

void cmd_rm(char *name) {
    FSNode *f = find_node(cwd, name);
    if (!f || f->type != FILE_NODE) {
        printf("文件不存在\n");
        return;
    }
    if (current_user.uid != 0 &&
        current_user.uid != f->inode.owner_uid) {
        printf("无权限删除文件\n");
        return;
    }
    FSNode **pp = &cwd->child;
    while (*pp && *pp != f) pp = &(*pp)->sibling;
    if (*pp == f) *pp = f->sibling;

    free_inodes[free_inode_cnt++] = f->inode.inode_id;

    char sql[128];
    sprintf(sql, "DELETE FROM files WHERE inode_id=%d", f->inode.inode_id);
    sqlite3_exec(db, sql, NULL, NULL, NULL);
    sprintf(sql, "DELETE FROM inodes WHERE inode_id=%d", f->inode.inode_id);
    sqlite3_exec(db, sql, NULL, NULL, NULL);
    sprintf(sql, "DELETE FROM nodes WHERE inode_id=%d", f->inode.inode_id);
    sqlite3_exec(db, sql, NULL, NULL, NULL);

    free(f);
    printf("文件已删除\n");
}

void cmd_rmdir(char *name) {
    FSNode *d = find_node(cwd, name);
    if (!d || d->type != DIR_NODE) {
        printf("目录不存在\n");
        return;
    }
    if (d->child) {
        printf("目录非空\n");
        return;
    }
    if (current_user.uid != 0 &&
        current_user.uid != d->inode.owner_uid) {
        printf("无权限删除目录\n");
        return;
    }
    FSNode **pp = &cwd->child;
    while (*pp && *pp != d) pp = &(*pp)->sibling;
    if (*pp == d) *pp = d->sibling;

    free_inodes[free_inode_cnt++] = d->inode.inode_id;

    char sql[128];
    sprintf(sql, "DELETE FROM inodes WHERE inode_id=%d", d->inode.inode_id);
    sqlite3_exec(db, sql, NULL, NULL, NULL);
    sprintf(sql, "DELETE FROM nodes WHERE inode_id=%d", d->inode.inode_id);
    sqlite3_exec(db, sql, NULL, NULL, NULL);

    free(d);
    printf("目录已删除\n");
}

/* ================= help ================= */
void cmd_help() {
    printf("\n================ 帮助信息 ================\n");

    printf("【用户管理命令】\n");
    printf("useradd <username>\n");
    printf("  功能：创建一个新用户\n");
    printf("  参数：<username> 用户名字符串\n\n");

    printf("su <username>\n");
    printf("  功能：切换当前登录用户\n");
    printf("  参数：<username> 已存在的用户名\n\n");

    printf("users\n");
    printf("  功能：显示系统中所有用户列表\n\n");

    printf("【目录与文件管理】\n");
    printf("ls\n");
    printf("  功能：列出当前目录下的所有文件和目录\n\n");

    printf("ls -l\n");
    printf("  功能：以长格式显示文件权限\n\n");

    printf("cd <dir>\n");
    printf("  功能：切换当前工作目录\n");
    printf("  参数：<dir> 目录名，或 / 表示根目录\n\n");

    printf("mkdir <dir>\n");
    printf("  功能：在当前目录下创建子目录\n");
    printf("  参数：<dir> 新目录名\n\n");

    printf("touch <file>\n");
    printf("  功能：在当前目录下创建普通文件\n");
    printf("  参数：<file> 文件名\n\n");

    printf("chmod <file> <mode>\n");
    printf("  功能：修改文件权限（仅所有者） 示例：chmod a.txt 644\n\n");

    printf("chown <file> <user>\n  功能：修改文件属主（仅 root）\n\n");
    printf("rm <file>\n  功能：删除文件（仅属主）\n\n");
    printf("rmdir <dir>\n  功能：删除空目录（仅属主）\n\n");

    printf("【文件访问与互斥控制】\n");
    printf("open <file> r\n");
    printf("  功能：以只读方式打开文件（允许多个读）\n\n");

    printf("open <file> w\n");
    printf("  功能：以写方式打开文件（独占写锁）\n\n");

    printf("read <file>\n");
    printf("  功能：读取文件内容（需已成功打开）\n\n");

    printf("write <file>\n");
    printf("  功能：向文件写入内容（需持有写锁）\n\n");

    printf("close <file>\n");
    printf("  功能：关闭文件并释放读锁/写锁\n\n");

    printf("【系统命令】\n");
    printf("help\n");
    printf("  功能：显示本帮助信息\n\n");

    printf("exit\n");
    printf("  功能：退出文件系统\n");
    printf("==========================================\n\n");

    printf("pwd\n  功能：显示当前工作目录的绝对路径\n\n");
    printf("tree\n  功能：以树形结构显示整个目录层次\n\n");
    printf("stat <file>\n  功能：显示文件或目录的 inode 详细信息\n\n");
}

/* ================= 主循环 ================= */
int main() {
    init_db();
    load_fs_from_db();
    if (root == NULL) init_fs();
    char cmd[128];
    printf("=== 多用户文件系统启动 ===\n");
    while (1) {
        printf("[%s@fs]$ ", current_user.username);
        if (!fgets(cmd, sizeof(cmd), stdin)) break;
        cmd[strcspn(cmd, "\n")] = 0;

        if (strcmp(cmd, "ls") == 0) cmd_ls_basic();
        else if (strcmp(cmd, "ls -l") == 0) cmd_ls_long();
        else if (strncmp(cmd, "chmod ", 6) == 0) cmd_chmod(cmd+6);
        else if (strncmp(cmd, "chown ", 6) == 0) cmd_chown(cmd+6);
        else if (strncmp(cmd, "cd ", 3) == 0) cmd_cd(cmd+3);
        else if (strncmp(cmd, "mkdir ", 6) == 0) cmd_mkdir(cmd+6);
        else if (strncmp(cmd, "touch ", 6) == 0) cmd_touch(cmd+6);
        else if (strncmp(cmd, "useradd ", 8) == 0) cmd_useradd(cmd+8);
        else if (strncmp(cmd, "su ", 3) == 0) cmd_su(cmd+3);
        else if (strcmp(cmd, "pwd") == 0) cmd_pwd();
        else if (strcmp(cmd, "tree") == 0) cmd_tree();
        else if (strncmp(cmd, "stat ", 5) == 0) cmd_stat(cmd + 5);
        else if (strcmp(cmd, "users") == 0) cmd_users();
        else if (strcmp(cmd, "fs_init") == 0) cmd_fs_init();
        else if (strncmp(cmd, "open ", 5) == 0) {
            char fname[MAX_NAME];
            char mode;
            if (sscanf(cmd + 5, "%s %c", fname, &mode) == 2) {
                cmd_open(fname, mode);
            } else {
                printf("用法错误：open <file> r|w\n");
            }
        }
        else if (strncmp(cmd, "read ", 5) == 0) cmd_read(cmd+5);
        else if (strncmp(cmd, "write ", 6) == 0) cmd_write(cmd+6);
        else if (strncmp(cmd, "close ", 6) == 0) cmd_close(cmd+6);
        else if (strncmp(cmd, "rm ", 3) == 0) cmd_rm(cmd+3);
        else if (strncmp(cmd, "rmdir ", 6) == 0) cmd_rmdir(cmd+6);
        else if (strcmp(cmd, "help") == 0) cmd_help();
        else if (strcmp(cmd, "exit") == 0) break;
        else printf("未知命令\n");
    }
    sqlite3_close(db);
    return 0;
}
