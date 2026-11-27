/*
 * ============================================================================
 * mqtt_client.h —— Qt 封装：内部调用 hub_mqtt
 * ----------------------------------------------------------------------------
 * 【为何需要这一层】
 *   hub_mqtt 的回调在 mosquitto 网络线程；Qt 控件只能在 GUI 线程改。
 *   本类把 C 回调通过 QueuedConnection 切回对象所在线程，再 emit 信号，
 *   供 MainWindow 用普通 connect 使用。
 *
 * 【使用顺序】
 *   setConfig → start → （信号 connected / messageReceived）
 *   → publishEvent / publish → stop（析构也会 stop）
 * ============================================================================
 */

#pragma once

#include <QObject>
#include <QString>
#include <QByteArray>

namespace net {

/** Qt 侧配置；字段含义同 hub_mqtt_config_t */
struct MqttConfig {
    QString host = QStringLiteral("mqtt.bemfa.com");
    int port = 9501;
    QString clientId;   /* 巴法云：填私钥 UID */
    QString username;   /* 方式一可空 */
    QString password;
    QString cmdTopic;   /* 默认 rk3566cmd */
    QString eventTopic; /* 默认 rk3566event */
    QString dataTopic;
    int keepaliveSec = 30;
};

class MqttClient : public QObject {
    Q_OBJECT

public:
    explicit MqttClient(QObject *parent = nullptr);
    ~MqttClient() override;

    void setConfig(const MqttConfig &cfg);
    const MqttConfig &config() const { return m_cfg; }

    /** 创建底层 hub_mqtt 并异步连接；已启动则直接 true */
    bool start();
    void stop();
    bool isConnected() const;

public slots:
    /** 发布到任意主题 */
    bool publish(const QString &topic, const QByteArray &payload, int qos = 1);
    /** 发布到 eventTopic（值守事件 / ack） */
    bool publishEvent(const QByteArray &payload, int qos = 1);
    /** 发布到 dataTopic */
    bool publishData(const QByteArray &payload, int qos = 0);

signals:
    void connected();
    void disconnected();
    /** 收到订阅主题上的消息（通常是 cmd） */
    void messageReceived(const QString &topic, const QByteArray &payload);
    void errorOccurred(const QString &message);

private:
    /* ---- 静态 C 回调：签名匹配 hub_mqtt_callbacks_t，内部再切回 Qt 线程 ---- */
    static void onConnectedC(void *user);
    static void onDisconnectedC(void *user, int rc);
    static void onMessageC(void *user, const char *topic, const void *payload, int len);
    static void onErrorC(void *user, const char *message);

    MqttConfig m_cfg;
    void *m_c = nullptr; /* 实际类型 hub_mqtt_t*，避免头文件依赖 mosquitto */
};

} // namespace net
