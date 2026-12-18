#include <iostream>
#include <vector>
#include <string>
using namespace std;
// ===== 歌曲类 =====
class Song {
private:
    string name;
    string singer;
public:
    Song(string name, string singer) {
        this->name = name;
        this->singer = singer;
    }
    string getInfo() {
        return name + " - " + singer;
    }
};
// ===== 迭代器接口 =====
class Iterator {
public:
    virtual bool hasNext() = 0;
    virtual Song* next() = 0;
    virtual ~Iterator() {}
};
// ===== 具体迭代器 =====
class SongIterator : public Iterator {
private:
    vector<Song*> songs;
    int index = 0;
public:
    SongIterator(vector<Song*> songs) {
        this->songs = songs;
    }
    bool hasNext() override {
        return index < songs.size();
    }
    Song* next() override {
        return songs[index++];
    }
};
// ===== 聚合类：播放列表 =====
class SongList {
private:
    vector<Song*> songs;
public:
    void addSong(Song* song) {
        songs.push_back(song);
    }
    Iterator* createIterator() {
        return new SongIterator(songs);
    }
};
// ===== 客户端测试 =====
int main() {
    SongList playlist;
    playlist.addSong(new Song("孤勇者", "陈奕迅"));
    playlist.addSong(new Song("稻香", "周杰伦"));
    playlist.addSong(new Song("光年之外", "邓紫棋"));
    Iterator* it = playlist.createIterator();
    cout << "开始播放：" << endl;
    while (it->hasNext()) {
        Song* song = it->next();
        cout << "正在播放：" << song->getInfo() << endl;
    }
    return 0;
}
