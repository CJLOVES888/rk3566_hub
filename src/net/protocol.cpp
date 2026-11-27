/*
 * ============================================================================
 * protocol.cpp —— Qt 封装 → hub_protocol.c
 * ----------------------------------------------------------------------------
 * 桥接策略：
 *   build：QJsonObject → 紧凑 JSON 字符串 → cJSON_Parse → hub_protocol_build
 *   parse：hub_protocol_parse → PrintUnformatted → QJsonDocument
 *
 * 存在一次 JSON 往返转换，换取 UI 继续用熟悉的 QJsonObject；
 * MQTT 频率很低，性能可接受。
 * ============================================================================
 */

#include "protocol.h"

#include "hub_protocol.h"

#include <QJsonDocument>
#include <cstdlib>

namespace net {

QString makeMsgId()
{
    char id[16];
    hub_protocol_make_id(id, sizeof(id));
    return QString::fromUtf8(id);
}

qint64 nowTs()
{
    return static_cast<qint64>(hub_protocol_now_ts());
}

/**
 * buildMessage —— UI 拼好的 payload 交给 C 层套信封
 * hub_protocol_build 成功后会接管 payloadObj，调用方不必再 Delete
 */
QByteArray buildMessage(const QString &type,
                        const QJsonObject &payload,
                        const QString &id)
{
    const QByteArray payloadJson =
        QJsonDocument(payload).toJson(QJsonDocument::Compact);
    cJSON *payloadObj = cJSON_Parse(payloadJson.constData());
    if (!payloadObj) {
        payloadObj = cJSON_CreateObject();
    }

    const QByteArray typeUtf8 = type.toUtf8();
    const QByteArray idUtf8 = id.toUtf8();
    char *out = nullptr;
    if (!hub_protocol_build(typeUtf8.constData(), payloadObj,
                            id.isEmpty() ? nullptr : idUtf8.constData(), &out)
        || !out) {
        return {};
    }
    const QByteArray result(out);
    free(out); /* hub_protocol_build 用的是 cJSON_Print，需 free */
    return result;
}

/**
 * parseMessage —— 字节流 → QJsonObject，供 MainWindow 读 id / action
 */
bool parseMessage(const QByteArray &raw, QJsonObject *out)
{
    if (!out) {
        return false;
    }
    cJSON *root = nullptr;
    if (!hub_protocol_parse(raw.constData(), static_cast<size_t>(raw.size()), &root)
        || !root) {
        return false;
    }
    char *printed = cJSON_PrintUnformatted(root);
    cJSON_Delete(root);
    if (!printed) {
        return false;
    }
    const QJsonDocument doc = QJsonDocument::fromJson(QByteArray(printed));
    free(printed);
    if (!doc.isObject()) {
        return false;
    }
    *out = doc.object();
    return true;
}

/**
 * payloadAction —— 走 C 层统一取 action，避免 UI 各写一套路径
 */
QString payloadAction(const QJsonObject &root)
{
    const QByteArray raw = QJsonDocument(root).toJson(QJsonDocument::Compact);
    cJSON *obj = cJSON_Parse(raw.constData());
    if (!obj) {
        return {};
    }
    char action[128];
    const int ok = hub_protocol_payload_action(obj, action, sizeof(action));
    cJSON_Delete(obj);
    return ok ? QString::fromUtf8(action) : QString();
}

} // namespace net
