package main

import (
	"crypto/sha256"
	"encoding/hex"
	"fmt"

	"github.com/btcsuite/btcd/btcutil/base58"
	"golang.org/x/crypto/ripemd160"
)

// HASH160: SHA256 -> RIPEMD160
func hash160(data []byte) []byte {
	h1 := sha256.Sum256(data)
	h2 := ripemd160.New()
	h2.Write(h1[:])
	return h2.Sum(nil)
}

// HASH256: SHA256 -> SHA256
func hash256(data []byte) []byte {
	h1 := sha256.Sum256(data)
	h2 := sha256.Sum256(h1[:])
	return h2[:]
}

// 生成比特币测试网地址
func generateTestnetAddress(publicKeyHex string, versionByte byte) string {
	// 将十六进制公钥转换为字节
	pubKeyBytes, err := hex.DecodeString(publicKeyHex)
	if err != nil {
		panic(err)
	}

	// 添加版本字节（测试网为0x6f）
	// versionedPayload := append([]byte{versionByte}, pubKeyBytes...)

	// 计算HASH160
	hash160Result := hash160(pubKeyBytes)

	// 添加版本字节
	versionedHash := append([]byte{versionByte}, hash160Result...)

	// 计算校验码（HASH256的前4字节）
	checksum := hash256(versionedHash)[:4]

	// 拼接payload和校验码
	fullPayload := append(versionedHash, checksum...)

	// Base58编码
	address := base58.Encode(fullPayload)

	return address
}

func main() {
	// 给定的公钥
	publicKey1 := "02b1ebcdbac723f7444fdfb8e83b13bd14fe679c59673a519df6a1038c07b719c6"
	publicKey2 := "036e69a3e7c303935403d5b96c47b7c4fa8a80ca569735284a91d930f0f49afa86"

	// 比特币测试网版本字节
	versionByte := byte(0x6f)

	fmt.Println("===== 比特币测试网地址生成 =====")
	fmt.Printf("版本字节: 0x%02x (测试网)\n\n", versionByte)

	// 生成地址
	address1 := generateTestnetAddress(publicKey1, versionByte)
	address2 := generateTestnetAddress(publicKey2, versionByte)

	fmt.Println("公钥1:", publicKey1)
	fmt.Println("生成地址:", address1)
	fmt.Println()

	fmt.Println("公钥2:", publicKey2)
	fmt.Println("生成地址:", address2)
	fmt.Println()

	// 显示地址格式说明
	fmt.Println("===== 地址格式说明 =====")
	fmt.Println("地址前缀 'm' 或 'n' 表示传统测试网地址 (P2PKH)")
	fmt.Println("这种地址以字母 m 或 n 开头（测试网版本字节 0x6f）")
}
