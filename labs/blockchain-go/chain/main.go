package main

import "fmt"

func main() {
	blockchain := NewBlockchain()

	blockchain.AddBlock("Alice 向 Bob 转账 10 BTC")
	blockchain.AddBlock("Bob 向 Charlie 转账 5 BTC")

	for i, block := range blockchain.Blocks {
		fmt.Printf("========== 区块 %d ==========\n", i)
		fmt.Printf("时间戳: %d\n", block.Timestamp)
		fmt.Printf("数据: %s\n", block.Data)
		fmt.Printf("前一区块哈希: %s\n", block.PrevBlockHash)
		fmt.Printf("当前哈希: %s\n", block.Hash)
		fmt.Printf("Nonce: %d\n", block.Nonce)
		fmt.Println()
	}
}
