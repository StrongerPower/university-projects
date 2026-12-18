package main

import (
	"crypto/sha256"
	"fmt"
	"strconv"
	"time"
)

type Block struct {
	Timestamp     int64
	Data          string
	PrevBlockHash string
	Hash          string
	Nonce         int
}

func calculateHash(block Block) string {
	record := strconv.FormatInt(block.Timestamp, 10) +
		block.Data +
		block.PrevBlockHash +
		strconv.Itoa(block.Nonce)

	hash := sha256.Sum256([]byte(record))
	return fmt.Sprintf("%x", hash)
}

func NewBlock(data string, prevHash string) *Block {
	block := &Block{
		Timestamp:     time.Now().Unix(),
		Data:          data,
		PrevBlockHash: prevHash,
		Nonce:         0,
	}

	for {
		hash := calculateHash(*block)
		if hash[:4] == "0000" {
			block.Hash = hash
			break
		}
		block.Nonce++
	}

	return block
}
