/*
 * ============================================================================
 * protocol.h —— Qt 封装：内部调用 hub_protocol（cJSON）
 * ----------------------------------------------------------------------------
 * UI（MainWindow）可用 QJsonObject 拼业务 payload，再调用本头文件的
 * buildMessage / parseMessage；真正的信封字段与序列化在 hub_protocol.c。
 *
 * 典型用法：
 *   QJsonObject payload; payload["action"] = "person_near";
 *   QByteArray msg = net::buildMessage("event", payload);
 *   mqtt->publishEvent(msg);
 * ============================================================================
 */

#pragma once

#include <QByteArray>
#include <QJsonObject>
#include <QString>

namespace net {

/** 生成短消息 id（转发 hub_protocol_make_id） */
QString makeMsgId();

/** 当前 Unix 秒（转发 hub_protocol_now_ts） */
qint64 nowTs();

/**
 * 组装标准信封并输出紧凑 JSON 字节流
 * @param type     "event" / "ack" / "cmd" 等
 * @param payload  业务对象，将进入信封的 payload 字段
 * @param id       空则自动生成
 */
QByteArray buildMessage(const QString &type,
                        const QJsonObject &payload,
                        const QString &id = QString());

/**
 * 解析 MQTT 收到的 JSON
 * @param out 成功时写入根对象（含 type/id/ts/payload）
 * @return    解析失败返回 false
 */
bool parseMessage(const QByteArray &raw, QJsonObject *out);

/** 读取 root.payload.action；无则返回空 QString */
QString payloadAction(const QJsonObject &root);

} // namespace net
