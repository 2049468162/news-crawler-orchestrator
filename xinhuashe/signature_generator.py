#!/usr/bin/env python3
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
新华社API签名生成器
根据反编译的Java代码实现的签名算法

核心发现：
- 签名算法使用SM3（中国国密哈希算法）
- b0.o.p() 方法 = SM3哈希
- 原始密钥需要先通过SM3处理

使用方法:
    from signature_generator import generate_signature
    
    signature = generate_signature(
        timestamp=1234567890000,
        device_access_id="YOUR_DEVICE_ACCESS_ID",
        device_net="wifi",
        longitude=0.0,
        latitude=0.0,
        token="",
        request_body='{"cid":"174","ctype":1,"isPage":true,"source":0,"pageNum":1,"pageSize":15}'
    )
"""

import time
from gmssl import sm3, func



RAW_KEY = "YOUR_RAW_KEY"


def sm3_hash(text: str) -> str:
    """
    SM3哈希函数（对应Java中的b0.o.p()方法）
    
    SM3是中国国家密码管理局发布的哈希算法标准
    
    Args:
        text: 要哈希的文本
        
    Returns:
        64字符的十六进制哈希值
    """
    return sm3.sm3_hash(func.bytes_to_list(text.encode('utf-8')))


def get_encrypt_key() -> str:
    """
    获取加密密钥（对应Java中的encryptKey）
    Java代码: o.p("YOUR_RAW_KEY")
    
    实现: 对原始密钥进行SM3哈希
    
    Returns:
        加密后的密钥
    """
    return sm3_hash(RAW_KEY)


def generate_signature(
    timestamp: int = None,
    device_access_id: str = "YOUR_DEVICE_ACCESS_ID",
    device_net: str = "wifi",
    longitude: float = 0.0,
    latitude: float = 0.0,
    token: str = "",
    request_body: str = ""
) -> str:
    """
    生成API请求签名
    
    根据Java代码中的签名算法实现：
    1. 对原始密钥进行SM3哈希得到encryptKey
    2. 构建签名字符串: Key=<encryptKey>&Timestamp=<timestamp>&...
    3. 对签名字符串进行SM3哈希得到最终签名
    
    Args:
        timestamp: 时间戳（毫秒），如果为None则使用当前时间
        device_access_id: 设备访问ID
        device_net: 网络类型（wifi/4g/5g等）
        longitude: 经度
        latitude: 纬度
        token: 用户令牌（可选）
        request_body: 请求体内容（JSON字符串或空字符串）
        
    Returns:
        64字符的签名字符串
    """

    if timestamp is None:
        timestamp = int(time.time() * 1000)
    

    encrypt_key = get_encrypt_key()
    

    sign_string = (
        f"Key={encrypt_key}"
        f"&Timestamp={timestamp}"
        f"&DeviceAccessId={device_access_id}"
        f"&DeviceNet={device_net}"
        f"&Longitude={longitude}"
        f"&Latitude={latitude}"
        f"&Token={token}"
        f"&Request={request_body}"
    )
    

    signature = sm3_hash(sign_string)
    

    if __name__ == "__main__":
        print(f"\n[DEBUG] 加密密钥: {encrypt_key}")
        print(f"[DEBUG] 签名字符串: {sign_string[:200]}...")
        print(f"[DEBUG] 签名字符串长度: {len(sign_string)}")
    
    return signature


def generate_headers(
    timestamp: int = None,
    device_access_id: str = "YOUR_DEVICE_ACCESS_ID",
    device_net: str = "wifi",
    longitude: float = 0.0,
    latitude: float = 0.0,
    token: str = "",
    request_body: str = ""
) -> dict:
    """
    生成完整的请求头
    
    Args:
        同 generate_signature
        
    Returns:
        包含所有必需请求头的字典
    """
    if timestamp is None:
        timestamp = int(time.time() * 1000)
    
    signature = generate_signature(
        timestamp=timestamp,
        device_access_id=device_access_id,
        device_net=device_net,
        longitude=longitude,
        latitude=latitude,
        token=token,
        request_body=request_body
    )
    
    headers = {
        'Timestamp': str(timestamp),
        'Device-Access-Id': device_access_id,
        'Device-Net': device_net,
        'Longitude': str(longitude),
        'Latitude': str(latitude),
        'Signature': signature,
        'Content-Type': 'application/json; charset=UTF-8',
        'User-Agent': 'okhttp/4.9.0'
    }
    

    if token:
        headers['Token'] = token
    
    return headers


def test_signature():
    """
    测试签名生成
    使用抓包数据验证签名算法是否正确
    """
    print("=" * 60)
    print("签名生成测试 - SM3算法")
    print("=" * 60)
    

    timestamp = 1769624968090
    device_access_id = "YOUR_DEVICE_ACCESS_ID"
    device_net = "wifi"
    longitude = 0.0
    latitude = 0.0
    token = ""
    request_body = '{"cid":"174","ctype":1,"isPage":true,"source":0,"pageNum":1,"pageSize":15}'
    

    signature = generate_signature(
        timestamp=timestamp,
        device_access_id=device_access_id,
        device_net=device_net,
        longitude=longitude,
        latitude=latitude,
        token=token,
        request_body=request_body
    )
    

    expected_signature = "YOUR_SIGNATURE"
    
    print(f"\n生成的签名: {signature}")
    print(f"抓包的签名: {expected_signature}")
    print(f"\n签名匹配: {'✓ 成功' if signature == expected_signature else '✗ 失败'}")
    
    if signature != expected_signature:
        print("\n⚠️ 签名不匹配，可能的原因：")
        print("1. SM3实现细节不同")
        print("2. 参数拼接顺序或格式有误")
        print("3. 密钥处理方式不同")
        print("\n建议：检查SM3库的实现是否与BouncyCastle一致")
    else:
        print("\n✓ 签名算法验证成功！")
        print("现在可以生成任意请求的签名了")
    
    print("=" * 60)
    
    return signature == expected_signature


if __name__ == "__main__":

    success = test_signature()
    
    if success:
        print("\n示例：生成新的签名")
        print("-" * 60)
        

        headers = generate_headers(
            request_body='{"cid":"174","ctype":1,"isPage":true,"source":0,"pageNum":1,"pageSize":15}'
        )
        
        print("生成的请求头:")
        for key, value in headers.items():
            print(f"  {key}: {value}")


