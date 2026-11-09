# Bật và tắt trigger MQTT Security

## Tắt trigger

```sql
ALTER TABLE public.mqtt_security
DISABLE TRIGGER trig_a_i_sync_vmq_acl;

ALTER TABLE public.mqtt_security
DISABLE TRIGGER trig_a_u_sync_vmq_acl;

ALTER TABLE public.mqtt_security
DISABLE TRIGGER trig_a_d_sync_vmq_acl;
```

## Bật lại trigger

```sql
ALTER TABLE public.mqtt_security
ENABLE TRIGGER trig_a_i_sync_vmq_acl;

ALTER TABLE public.mqtt_security
ENABLE TRIGGER trig_a_u_sync_vmq_acl;

ALTER TABLE public.mqtt_security
ENABLE TRIGGER trig_a_d_sync_vmq_acl;
```

> [!IMPORTANT]
> Luôn bật lại trigger sau khi hoàn tất thao tác bảo trì để tránh mất đồng bộ dữ liệu.
