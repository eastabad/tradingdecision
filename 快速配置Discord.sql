-- 添加Discord Webhook配置
-- 请将下面的 YOUR_WEBHOOK_URL 替换为您的实际Discord Webhook URL

INSERT INTO discord_dm_targets (name, webhook_url, is_active)
VALUES ('主通知频道', 'https://discord.com/api/webhooks/YOUR_WEBHOOK_URL', true);

-- 查看已配置的webhook
SELECT * FROM discord_dm_targets;
