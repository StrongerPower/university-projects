package main

import (
	"crypto/sha256"
	"encoding/hex"
	"fmt"
)

// MerkleTreeNode 表示Merkle树的节点
type MerkleTreeNode struct {
	Hash     string
	Left     *MerkleTreeNode
	Right    *MerkleTreeNode
	IsLeaf   bool
	Data     string
}

// MerkleTree 表示整个Merkle树
type MerkleTree struct {
	Root      *MerkleTreeNode
	LeafCount int
	Leaves    []*MerkleTreeNode
}

// 计算数据的SHA256哈希
func hash(data string) string {
	h := sha256.Sum256([]byte(data))
	return hex.EncodeToString(h[:])
}

// 计算两个哈希值拼接后的哈希（用于父节点计算）
func hashPair(left, right string) string {
	combined := left + right
	return hash(combined)
}

// 创建Merkle树
func createMerkleTree(data []string) *MerkleTree {
	if len(data) == 0 {
		return nil
	}

	// 创建叶子节点
	leaves := make([]*MerkleTreeNode, len(data))
	for i, d := range data {
		leaves[i] = &MerkleTreeNode{
			Hash:   hash(d),
			IsLeaf: true,
			Data:   d,
		}
	}

	// 构建Merkle树
	currentLevel := leaves
	for len(currentLevel) > 1 {
		nextLevel := make([]*MerkleTreeNode, 0)
		for i := 0; i < len(currentLevel); i += 2 {
			left := currentLevel[i]
			var right *MerkleTreeNode
			if i+1 < len(currentLevel) {
				right = currentLevel[i+1]
			} else {
				// 奇数个节点，复制最后一个节点
				right = currentLevel[i]
			}

			parentHash := hashPair(left.Hash, right.Hash)
			parent := &MerkleTreeNode{
				Hash:  parentHash,
				Left:  left,
				Right: right,
			}
			nextLevel = append(nextLevel, parent)
		}
		currentLevel = nextLevel
	}

	return &MerkleTree{
		Root:      currentLevel[0],
		LeafCount: len(data),
		Leaves:    leaves,
	}
}

// 打印Merkle树
func printTree(node *MerkleTreeNode, level int, prefix string) {
	if node == nil {
		return
	}

	indent := ""
	for i := 0; i < level; i++ {
		indent += "    "
	}

	if node.IsLeaf {
		fmt.Printf("%s%s[叶子] 数据: %q -> Hash: %s\n", indent, prefix, node.Data, node.Hash[:16]+"...")
	} else {
		fmt.Printf("%s%s[内部] Hash: %s\n", indent, prefix, node.Hash[:16]+"...")
	}

	printTree(node.Left, level+1, "L-")
	printTree(node.Right, level+1, "R-")
}

// 获取指定叶子节点的Merkle证明路径
func getMerkleProof(tree *MerkleTree, index int) []string {
	if tree == nil || index < 0 || index >= tree.LeafCount {
		return nil
	}

	proof := []string{}
	currentLevel := tree.Leaves
	currentIndex := index

	for len(currentLevel) > 1 {
		var siblingIndex int
		if currentIndex%2 == 0 {
			siblingIndex = currentIndex + 1
		} else {
			siblingIndex = currentIndex - 1
		}

		// 添加兄弟节点的哈希到证明
		if siblingIndex < len(currentLevel) {
			proof = append(proof, currentLevel[siblingIndex].Hash)
		} else {
			proof = append(proof, currentLevel[currentIndex].Hash)
		}

		// 计算下一层
		nextLevel := make([]*MerkleTreeNode, 0)
		for i := 0; i < len(currentLevel); i += 2 {
			left := currentLevel[i]
			right := left
			if i+1 < len(currentLevel) {
				right = currentLevel[i+1]
			}
			parentHash := hashPair(left.Hash, right.Hash)
			parent := &MerkleTreeNode{Hash: parentHash, Left: left, Right: right}
			nextLevel = append(nextLevel, parent)
		}

		currentLevel = nextLevel
		currentIndex = currentIndex / 2
	}

	return proof
}

// 验证Merkle证明
func verifyMerkleProof(data, rootHash string, proof []string, leafIndex int) bool {
	currentHash := hash(data)

	for _, siblingHash := range proof {
		if leafIndex%2 == 0 {
			currentHash = hashPair(currentHash, siblingHash)
		} else {
			currentHash = hashPair(siblingHash, currentHash)
		}
		leafIndex = leafIndex / 2
	}

	return currentHash == rootHash
}

// 比较两个Merkle树，找出不同的叶子节点索引
func compareMerkleTree(tree1, tree2 *MerkleTree) int {
	if tree1 == nil || tree2 == nil {
		return -1
	}

	if tree1.LeafCount != tree2.LeafCount {
		return -1
	}

	// 逐个比较叶子节点的哈希值
	for i := 0; i < tree1.LeafCount; i++ {
		if tree1.Leaves[i].Hash != tree2.Leaves[i].Hash {
			return i
		}
	}

	return -1 // 没有发现差异
}

func main() {
	// 叶子节点数为16
	transactions := []string{
		"Transaction0", "Transaction1", "Transaction2", "Transaction3",
		"Transaction4", "Transaction5", "Transaction6", "Transaction7",
		"Transaction8", "Transaction9", "Transaction10", "Transaction11",
		"Transaction12", "Transaction13", "Transaction14", "Transaction15",
	}

	fmt.Println("===== 实验3: Merkle Tree =====")
	fmt.Println("\n【第一步】构建叶子节点数为16的Merkle Tree\n")

	// 创建Merkle树
	tree := createMerkleTree(transactions)

	// 打印树结构
	fmt.Println("Merkle树结构:")
	printTree(tree.Root, 0, "")

	fmt.Printf("\n根哈希 (Merkle Root): %s\n", tree.Root.Hash)
	fmt.Printf("叶子节点数量: %d\n", tree.LeafCount)

	// 获取并验证Merkle证明
	fmt.Println("\n【验证Merkle Proof】")
	testIndex := 3
	proof := getMerkleProof(tree, testIndex)
	fmt.Printf("为叶子节点 [%d] (数据: %q) 生成的Merkle证明:\n", testIndex, transactions[testIndex])
	for i, p := range proof {
		fmt.Printf("  Level %d: %s...\n", i+1, p[:16])
	}

	isValid := verifyMerkleProof(transactions[testIndex], tree.Root.Hash, proof, testIndex)
	fmt.Printf("\n验证结果: %v\n", isValid)

	// 第二步：修改叶子节点数据并重新生成
	fmt.Println("\n\n【第二步】修改叶子节点数据并重新生成Hash值\n")

	// 修改第5个叶子节点
	modifiedTransactions := make([]string, len(transactions))
	copy(modifiedTransactions, transactions)
	modifiedTransactions[5] = "Transaction5_MODIFIED" // 修改数据

	// 重新构建Merkle树
	treeModified := createMerkleTree(modifiedTransactions)

	fmt.Println("修改后的Merkle树结构:")
	printTree(treeModified.Root, 0, "")

	fmt.Printf("\n原始根哈希: %s\n", tree.Root.Hash)
	fmt.Printf("修改后根哈希: %s\n", treeModified.Root.Hash)

	// 定位修改位置
	fmt.Println("\n【定位修改位置】")
	diffIndex := compareMerkleTree(tree, treeModified)
	if diffIndex >= 0 {
		fmt.Printf("✅ 发现差异位于叶子节点索引: %d\n", diffIndex)
		fmt.Printf("   原始数据: %q\n", transactions[diffIndex])
		fmt.Printf("   修改后数据: %q\n", modifiedTransactions[diffIndex])
		fmt.Printf("   原始Hash: %s\n", tree.Leaves[diffIndex].Hash)
		fmt.Printf("   修改后Hash: %s\n", treeModified.Leaves[diffIndex].Hash)
	} else {
		fmt.Println("❌ 未发现差异")
	}

	// 演示Merkle树的特点：修改一个叶子节点会导致整条路径的哈希改变
	fmt.Println("\n【演示Merkle树防篡改特性】")
	fmt.Println("比较原始树和修改树的各层哈希:")
	for i := 0; i < tree.LeafCount; i++ {
		if tree.Leaves[i].Hash != treeModified.Leaves[i].Hash {
			fmt.Printf("  叶子节点 %d: 不同\n", i)
		}
	}
}
