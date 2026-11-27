/*
 * ============================================================================
 * hub_mqtt.h —— libmosquitto 封装（巴法云 / 通用 Broker）
 * ----------------------------------------------------------------------------
 * 【模块职责】
 *   把 MQTT 连接、订阅、发布封装成稳定 C API，供 Qt 的 MqttClient 调用。
 *
 * 【巴法云约定（门卫视）】
 *   Host: mqtt.bemfa.com  Port: 9501
 *   认证方式一：ClientId = 用户私钥 UID（用户名/密码可空）
 *   主题（控制台需预先创建，无斜杠）：
 *     rk3566cmd    手机 → 板子（板子订阅）
 *     rk3566event  板子 → 手机（板子发布）
 *
 * 【线程模型】
 *   mosquitto_loop_start() 会在库内部起网络线程；
 *   on_connected / on_message 等回调都在该线程触发。
 *   Qt 侧必须把回调切回 UI 线程后再改控件（见 mqtt_client.cpp）。
 * ============================================================================
 */

#pragma once

#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

/** 不透明句柄：内部含 mosquitto 指针、配置与回调 */
typedef struct hub_mqtt hub_mqtt_t;

/**
 * MQTT 连接与主题配置
 * client_id：巴法云场景下通常等于私钥 UID，不能为空
 */
typedef struct hub_mqtt_config {
    char host[128];         /* Broker 地址，默认 mqtt.bemfa.com */
    int port;               /* 端口，默认 9501 */
    char client_id[128];    /* ClientId / UID */
    char username[128];     /* 方式一可空；方式二填 appID */
    char password[128];     /* 方式一可空；方式二填 secret */
    char cmd_topic[128];    /* 板子订阅：收手机指令 */
    char event_topic[128];  /* 板子发布：值守/状态事件 */
    char data_topic[128];   /* 可选数据主题，可与 event 相同 */
    int keepalive_sec;      /* 心跳间隔秒，默认 30 */
} hub_mqtt_config_t;

/**
 * 回调表：全部在 mosquitto 网络线程中调用
 * user：一般为 Qt 对象指针（MqttClient*），供回调里转回 C++
 */
typedef struct hub_mqtt_callbacks {
    void *user;
    void (*on_connected)(void *user);
    void (*on_disconnected)(void *user, int rc);
    void (*on_message)(void *user, const char *topic, const void *payload, int payload_len);
    void (*on_error)(void *user, const char *message);
} hub_mqtt_callbacks_t;

/** 填入巴法云常用默认值（host/port/主题/keepalive） */
void hub_mqtt_config_default(hub_mqtt_config_t *cfg);

/** 进程级：mosquitto 库 init/cleanup，可成对多次调用 */
void hub_mqtt_lib_init(void);
void hub_mqtt_lib_cleanup(void);

/**
 * 创建客户端对象（尚未连接）
 * 要求 cfg->client_id 非空；失败返回 NULL
 */
hub_mqtt_t *hub_mqtt_create(const hub_mqtt_config_t *cfg, const hub_mqtt_callbacks_t *cbs);

/** 停止并释放；可对 NULL 安全调用 */
void hub_mqtt_destroy(hub_mqtt_t *m);

/**
 * 异步连接 Broker，并启动 loop 线程
 * 成功返回 1；真正「已连接」以 on_connected 为准
 */
int hub_mqtt_start(hub_mqtt_t *m);

/** 停止 loop、断开连接、销毁 mosquitto 实例 */
void hub_mqtt_stop(hub_mqtt_t *m);

/** 是否已收到 CONNACK 成功（1=已连接） */
int hub_mqtt_is_connected(const hub_mqtt_t *m);

/**
 * 向指定主题发布
 * qos：0/1/2；成功返回 1（需已连接）
 */
int hub_mqtt_publish(hub_mqtt_t *m, const char *topic, const void *payload, int payload_len,
                     int qos);

/** 发布到 cfg.event_topic（值守事件等） */
int hub_mqtt_publish_event(hub_mqtt_t *m, const void *payload, int payload_len, int qos);

/** 发布到 cfg.data_topic */
int hub_mqtt_publish_data(hub_mqtt_t *m, const void *payload, int payload_len, int qos);

/** 只读访问当前配置；m 为空返回 NULL */
const hub_mqtt_config_t *hub_mqtt_config(const hub_mqtt_t *m);

#ifdef __cplusplus
}
#endif
