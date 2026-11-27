/*
 * ============================================================================
 * hub_protocol.h —— 三端统一 JSON 消息（cJSON）
 * ----------------------------------------------------------------------------
 * 【信封格式】板端 / 手机 / PC 共用：
 *   {
 *     "type": "cmd|data|event|ack",
 *     "id":   "a1b2c3d4",          // 短消息 id，便于 ack 对应
 *     "ts":   1730000000,          // Unix 秒
 *     "payload": { ... }           // 业务字段，如 action、tip、screen_on
 *   }
 *
 * 【与 MQTT 的关系】
 *   本模块只负责 JSON 组包/解析，不负责收发。
 *   收发由 hub_mqtt 完成；主题仍是 rk3566cmd / rk3566event。
 *
 * 【内存约定】
 *   hub_protocol_build 成功后 *out_json 需 free()；
 *   hub_protocol_parse 成功后 *out 需 cJSON_Delete()；
 *   build 成功时会接管并释放传入的 payload 节点。
 * ============================================================================
 */

#pragma once

#include <stddef.h>
#include <stdint.h>

#include "storage/cJSON.h"

#ifdef __cplusplus
extern "C" {
#endif

/**
 * 生成最多 8 个十六进制字符的短 id，写入 out（保证 NUL 结尾）
 * 板端优先读 /dev/urandom；失败则用时间+pid 混合
 */
void hub_protocol_make_id(char *out, size_t out_sz);

/** 当前 Unix 时间戳（秒） */
int64_t hub_protocol_now_ts(void);

/**
 * 组装一条标准消息并序列化为紧凑 JSON（无换行，适合 MQTT payload）
 *
 * @param type      "event" / "ack" / "cmd" 等
 * @param payload   业务对象；可为 NULL（自动建空对象）；成功则所有权转给本函数
 * @param id        消息 id；空则自动生成
 * @param out_json  输出字符串指针；调用方 free(*out_json)
 * @return          1 成功，0 失败（失败时会尽量释放 payload）
 */
int hub_protocol_build(const char *type, cJSON *payload, const char *id, char **out_json);

/**
 * 解析 JSON 字符串为 cJSON 对象树
 * @param raw  输入；需是以 NUL 结尾的 C 字符串（MQTT 侧通常会保证）
 * @param len  保留参数，当前实现主要依赖 NUL 结尾
 * @param out  成功时指向根对象，调用方 cJSON_Delete
 * @return     1 成功且根为 Object，0 失败
 */
int hub_protocol_parse(const char *raw, size_t len, cJSON **out);

/**
 * 读取 root.payload.action 字符串
 * @return 1 取到；0 结构不存在或不是字符串
 */
int hub_protocol_payload_action(const cJSON *root, char *out, size_t out_sz);

#ifdef __cplusplus
}
#endif
