/*
 * Bench firmware for openspec/changes/prove-the-apple-tv-link.
 *
 * A Bluetooth HID device with three input reports: keyboard, consumer
 * control and system control. Each key is sent from the serial shell
 * (`hid key`, `hid consumer`, `hid system`), from the kit's buttons, or
 * from the twelve keys when built for the rev A board.
 * Pairing needs no code and no confirmation, because the remote has no
 * display.
 *
 * SPDX-License-Identifier: MIT
 */

#include <stdlib.h>
#include <string.h>

#include <zephyr/kernel.h>
#include <zephyr/settings/settings.h>
#include <zephyr/shell/shell.h>
#include <zephyr/sys/byteorder.h>
#include <zephyr/sys/printk.h>
#include <zephyr/sys/util.h>

#include <zephyr/bluetooth/bluetooth.h>
#include <zephyr/bluetooth/conn.h>
#include <zephyr/bluetooth/gatt.h>
#include <zephyr/bluetooth/hci.h>
#include <zephyr/bluetooth/services/bas.h>
#include <zephyr/bluetooth/uuid.h>

#include <bluetooth/services/hids.h>

/* The rev A board describes its keys in a "keys" node. The kit does not. */
#define ON_REMOTE DT_NODE_EXISTS(DT_NODELABEL(keys))

#if ON_REMOTE
#include <zephyr/drivers/gpio.h>
#else
#include <dk_buttons_and_leds.h>
#endif

#define RETRY_MS       20
#define TAP_MS         60
#define UNTIL_RELEASED (-1)

enum report {
	REPORT_KEYBOARD = 0,
	REPORT_CONSUMER,
	REPORT_SYSTEM,
	REPORT_COUNT,
};

static const uint8_t report_size[REPORT_COUNT] = {8, 2, 1};
static const char *const report_name[REPORT_COUNT] = {"key", "consumer", "system"};

BT_HIDS_DEF(hids_obj, 8, 2, 1);

#if ON_REMOTE
/* The status light D2 blinks while advertising. The debug light D3,
 * under the front shell, is on while the link is encrypted.
 */
static const struct gpio_dt_spec light_status = GPIO_DT_SPEC_GET(DT_ALIAS(led_status), gpios);
static const struct gpio_dt_spec light_debug = GPIO_DT_SPEC_GET(DT_ALIAS(led_debug), gpios);

static void led_advertising(bool on)
{
	gpio_pin_set_dt(&light_status, on);
}

static void led_link_ready(bool on)
{
	gpio_pin_set_dt(&light_debug, on);
}
#else
static void led_advertising(bool on)
{
	dk_set_led(DK_LED1, on);
}

static void led_link_ready(bool on)
{
	dk_set_led(DK_LED2, on);
}
#endif

static const uint8_t report_map[] = {
	/* Report 1: keyboard, modifier byte, reserved byte, six keys. */
	0x05, 0x01,       /* Usage Page (Generic Desktop) */
	0x09, 0x06,       /* Usage (Keyboard) */
	0xA1, 0x01,       /* Collection (Application) */
	0x85, 0x01,       /*   Report ID (1) */
	0x05, 0x07,       /*   Usage Page (Keyboard) */
	0x19, 0xE0,       /*   Usage Minimum (Left Control) */
	0x29, 0xE7,       /*   Usage Maximum (Right GUI) */
	0x15, 0x00,       /*   Logical Minimum (0) */
	0x25, 0x01,       /*   Logical Maximum (1) */
	0x75, 0x01,       /*   Report Size (1) */
	0x95, 0x08,       /*   Report Count (8) */
	0x81, 0x02,       /*   Input (Data, Variable, Absolute) */
	0x75, 0x08,       /*   Report Size (8) */
	0x95, 0x01,       /*   Report Count (1) */
	0x81, 0x01,       /*   Input (Constant) */
	0x95, 0x06,       /*   Report Count (6) */
	0x15, 0x00,       /*   Logical Minimum (0) */
	0x26, 0xFF, 0x00, /*   Logical Maximum (255) */
	0x19, 0x00,       /*   Usage Minimum (0) */
	0x29, 0xFF,       /*   Usage Maximum (255) */
	0x81, 0x00,       /*   Input (Data, Array) */
	0xC0,             /* End Collection */

	/* Report 2: consumer control, one 16-bit usage. */
	0x05, 0x0C,       /* Usage Page (Consumer) */
	0x09, 0x01,       /* Usage (Consumer Control) */
	0xA1, 0x01,       /* Collection (Application) */
	0x85, 0x02,       /*   Report ID (2) */
	0x15, 0x00,       /*   Logical Minimum (0) */
	0x26, 0xFF, 0x03, /*   Logical Maximum (0x3FF) */
	0x19, 0x00,       /*   Usage Minimum (0) */
	0x2A, 0xFF, 0x03, /*   Usage Maximum (0x3FF) */
	0x75, 0x10,       /*   Report Size (16) */
	0x95, 0x01,       /*   Report Count (1) */
	0x81, 0x00,       /*   Input (Data, Array) */
	0xC0,             /* End Collection */

	/* Report 3: system control, one bit each for 0x81 to 0x83. */
	0x05, 0x01,       /* Usage Page (Generic Desktop) */
	0x09, 0x80,       /* Usage (System Control) */
	0xA1, 0x01,       /* Collection (Application) */
	0x85, 0x03,       /*   Report ID (3) */
	0x19, 0x81,       /*   Usage Minimum (System Power Down) */
	0x29, 0x83,       /*   Usage Maximum (System Wake Up) */
	0x15, 0x00,       /*   Logical Minimum (0) */
	0x25, 0x01,       /*   Logical Maximum (1) */
	0x75, 0x01,       /*   Report Size (1) */
	0x95, 0x03,       /*   Report Count (3) */
	0x81, 0x02,       /*   Input (Data, Variable, Absolute) */
	0x95, 0x05,       /*   Report Count (5) */
	0x81, 0x01,       /*   Input (Constant) */
	0xC0,             /* End Collection */
};

static const struct bt_data ad[] = {
	BT_DATA_BYTES(BT_DATA_GAP_APPEARANCE,
		      (CONFIG_BT_DEVICE_APPEARANCE >> 0) & 0xff,
		      (CONFIG_BT_DEVICE_APPEARANCE >> 8) & 0xff),
	BT_DATA_BYTES(BT_DATA_FLAGS, (BT_LE_AD_GENERAL | BT_LE_AD_NO_BREDR)),
	BT_DATA_BYTES(BT_DATA_UUID16_ALL, BT_UUID_16_ENCODE(BT_UUID_HIDS_VAL),
		      BT_UUID_16_ENCODE(BT_UUID_BAS_VAL)),
};

static const struct bt_data sd[] = {
	BT_DATA(BT_DATA_NAME_COMPLETE, CONFIG_BT_DEVICE_NAME, sizeof(CONFIG_BT_DEVICE_NAME) - 1),
};

static struct bt_conn *link;
static bool link_secure;
static bool advertising;
static bool advertise_when_free;

/* A press waits here until the link can carry it. One press at a time. */
static struct {
	bool waiting;
	enum report report;
	uint16_t usage;
	int hold_ms;
	int64_t pressed_at;
} press;

static bool key_down;
static enum report down_report;
static int max_wait_ms = 3000;

static void press_work_fn(struct k_work *work);
static void release_work_fn(struct k_work *work);
static K_WORK_DELAYABLE_DEFINE(press_work, press_work_fn);
static K_WORK_DELAYABLE_DEFINE(release_work, release_work_fn);

static void advertising_start(void)
{
	int err;

	if (advertising || link) {
		return;
	}

	err = bt_le_adv_start(BT_LE_ADV_CONN_FAST_1, ad, ARRAY_SIZE(ad), sd, ARRAY_SIZE(sd));
	if (err) {
		printk("advertising failed to start: %d\n", err);
		return;
	}
	advertising = true;
	printk("[%lld] advertising\n", k_uptime_get());
}

static void advertising_stop(void)
{
	bt_le_adv_stop();
	advertising = false;
}

static int report_fill(enum report report, uint16_t usage, uint8_t *data)
{
	memset(data, 0, report_size[report]);

	switch (report) {
	case REPORT_KEYBOARD:
		if (usage > 0xFF) {
			return -EINVAL;
		}
		if (usage >= 0xE0 && usage <= 0xE7) {
			data[0] = BIT(usage - 0xE0);
		} else {
			data[2] = usage;
		}
		return 0;
	case REPORT_CONSUMER:
		if (usage > 0x3FF) {
			return -EINVAL;
		}
		sys_put_le16(usage, data);
		return 0;
	case REPORT_SYSTEM:
		if (usage < 0x81 || usage > 0x83) {
			return -EINVAL;
		}
		data[0] = BIT(usage - 0x81);
		return 0;
	default:
		return -EINVAL;
	}
}

static int report_send(enum report report, const uint8_t *data)
{
	if (!link || !link_secure) {
		return -ENOTCONN;
	}
	return bt_hids_inp_rep_send(&hids_obj, link, report, data, report_size[report], NULL);
}

static void release_work_fn(struct k_work *work)
{
	uint8_t data[8] = {0};
	int err;

	if (!key_down) {
		return;
	}
	key_down = false;
	err = report_send(down_report, data);
	if (err) {
		printk("[%lld] release not sent: %d\n", k_uptime_get(), err);
	}
}

static void press_work_fn(struct k_work *work)
{
	uint8_t data[8];
	int64_t waited;
	int err;

	if (!press.waiting) {
		return;
	}

	waited = k_uptime_get() - press.pressed_at;
	if (waited > max_wait_ms) {
		press.waiting = false;
		printk("[%lld] dropped %s 0x%x after %lld ms, limit %d ms\n", k_uptime_get(),
		       report_name[press.report], press.usage, waited, max_wait_ms);
		return;
	}

	report_fill(press.report, press.usage, data);
	err = report_send(press.report, data);
	if (err) {
		/* No link yet, not encrypted yet, or the host has not subscribed yet. */
		k_work_reschedule(&press_work, K_MSEC(RETRY_MS));
		return;
	}

	press.waiting = false;
	key_down = true;
	down_report = press.report;
	printk("[%lld] sent %s 0x%x after %lld ms\n", k_uptime_get(), report_name[press.report],
	       press.usage, waited);
	if (press.hold_ms != UNTIL_RELEASED) {
		k_work_reschedule(&release_work, K_MSEC(press.hold_ms));
	}
}

static int key_press(enum report report, uint16_t usage, int hold_ms)
{
	uint8_t data[8];
	int err = report_fill(report, usage, data);

	if (err) {
		return err;
	}
	if (press.waiting) {
		printk("[%lld] replaced waiting %s 0x%x\n", k_uptime_get(),
		       report_name[press.report], press.usage);
	}
	if (key_down) {
		k_work_reschedule(&release_work, K_NO_WAIT);
	}

	press.report = report;
	press.usage = usage;
	press.hold_ms = hold_ms;
	press.pressed_at = k_uptime_get();
	press.waiting = true;

	if (!link) {
		printk("[%lld] link is down, holding %s 0x%x\n", k_uptime_get(),
		       report_name[report], usage);
		advertising_start();
	}
	k_work_reschedule(&press_work, K_NO_WAIT);
	return 0;
}

static void key_release(void)
{
	if (press.waiting && press.hold_ms == UNTIL_RELEASED) {
		/* Let go before the link came up: send it as a tap. */
		press.hold_ms = TAP_MS;
		return;
	}
	k_work_reschedule(&release_work, K_NO_WAIT);
}

static void bond_seen(const struct bt_bond_info *info, void *found)
{
	*(bool *)found = true;
}

static bool bonded(void)
{
	bool found = false;

	bt_foreach_bond(BT_ID_DEFAULT, bond_seen, &found);
	return found;
}

static void connected(struct bt_conn *conn, uint8_t err)
{
	char addr[BT_ADDR_LE_STR_LEN];

	bt_addr_le_to_str(bt_conn_get_dst(conn), addr, sizeof(addr));
	advertising = false;
	if (err) {
		printk("[%lld] connection to %s failed: 0x%02x\n", k_uptime_get(), addr, err);
		return;
	}

	printk("[%lld] connected %s\n", k_uptime_get(), addr);
	link = bt_conn_ref(conn);
	link_secure = false;
	bt_hids_connected(&hids_obj, conn);

	err = bt_conn_set_security(conn, BT_SECURITY_L2);
	if (err) {
		printk("security request failed: %d\n", err);
	}
}

static void disconnected(struct bt_conn *conn, uint8_t reason)
{
	printk("[%lld] disconnected, reason 0x%02x\n", k_uptime_get(), reason);
	bt_hids_disconnected(&hids_obj, conn);
	if (link) {
		bt_conn_unref(link);
		link = NULL;
	}
	link_secure = false;
	key_down = false;
	led_link_ready(false);

	/* A remote sleeps here and the next press starts advertising again.
	 * With no bond yet, keep advertising so the Apple TV can pair.
	 */
	advertise_when_free = press.waiting || !bonded();
}

/* The connection is only free for a new advertiser once it is recycled. */
static void recycled(void)
{
	if (advertise_when_free) {
		advertise_when_free = false;
		advertising_start();
	}
}

static void security_changed(struct bt_conn *conn, bt_security_t level, enum bt_security_err err)
{
	if (err) {
		printk("[%lld] security failed: level %u, error %d\n", k_uptime_get(), level, err);
		return;
	}
	printk("[%lld] encrypted, level %u\n", k_uptime_get(), level);
	link_secure = level >= BT_SECURITY_L2;
	if (link_secure) {
		led_link_ready(true);
	}
}

BT_CONN_CB_DEFINE(conn_callbacks) = {
	.connected = connected,
	.disconnected = disconnected,
	.security_changed = security_changed,
	.recycled = recycled,
};

static void pairing_complete(struct bt_conn *conn, bool bonded)
{
	printk("[%lld] paired, bonded: %d\n", k_uptime_get(), bonded);
}

static void pairing_failed(struct bt_conn *conn, enum bt_security_err reason)
{
	printk("[%lld] pairing failed: %d\n", k_uptime_get(), reason);
}

/* No bt_conn_auth_cb is registered, so pairing is Just Works. */
static struct bt_conn_auth_info_cb auth_info_callbacks = {
	.pairing_complete = pairing_complete,
	.pairing_failed = pairing_failed,
};

static void protocol_mode_changed(enum bt_hids_pm_evt evt, struct bt_conn *conn)
{
	printk("[%lld] host chose %s protocol\n", k_uptime_get(),
	       evt == BT_HIDS_PM_EVT_BOOT_MODE_ENTERED ? "boot" : "report");
}

static int hid_init(void)
{
	struct bt_hids_init_param param = {0};

	param.rep_map.data = report_map;
	param.rep_map.size = sizeof(report_map);
	param.info.bcd_hid = 0x0101;
	param.info.b_country_code = 0x00;
	param.info.flags = BT_HIDS_REMOTE_WAKE | BT_HIDS_NORMALLY_CONNECTABLE;
	param.pm_evt_handler = protocol_mode_changed;

	for (int i = 0; i < REPORT_COUNT; i++) {
		param.inp_rep_group_init.reports[i].size = report_size[i];
		param.inp_rep_group_init.reports[i].id = i + 1;
	}
	param.inp_rep_group_init.cnt = REPORT_COUNT;

	return bt_hids_init(&hids_obj, &param);
}

#if ON_REMOTE
/* The starting codes in the bench design, decision 3. A key is held for as long as it is
 * pressed. One key is sent at a time: a second key replaces the first.
 */
#define KEY(label, rep, code) \
	{ .pin = GPIO_DT_SPEC_GET(DT_NODELABEL(label), gpios), .name = #label, \
	  .report = rep, .usage = code }

static struct remote_key {
	struct gpio_dt_spec pin;
	const char *name;
	enum report report;
	uint16_t usage;
	uint8_t same;
	bool down;
} remote_keys[] = {
	KEY(key_up, REPORT_CONSUMER, 0x42),
	KEY(key_down, REPORT_CONSUMER, 0x43),
	KEY(key_left, REPORT_CONSUMER, 0x44),
	KEY(key_right, REPORT_CONSUMER, 0x45),
	KEY(key_select, REPORT_CONSUMER, 0x41),
	KEY(key_back, REPORT_CONSUMER, 0x46),
	KEY(key_home, REPORT_CONSUMER, 0x40),
	KEY(key_play, REPORT_CONSUMER, 0xCD),
	KEY(key_volup, REPORT_CONSUMER, 0xE9),
	KEY(key_voldn, REPORT_CONSUMER, 0xEA),
	KEY(key_mute, REPORT_CONSUMER, 0xE2),
	KEY(key_power, REPORT_SYSTEM, 0x82),
};

#define SCAN_MS 10
#define SETTLED 2 /* scans a key must read the same before it counts */

static struct remote_key *sending;

static void scan_work_fn(struct k_work *work);
static K_WORK_DELAYABLE_DEFINE(scan_work, scan_work_fn);

static void scan_work_fn(struct k_work *work)
{
	ARRAY_FOR_EACH_PTR(remote_keys, key) {
		bool down = gpio_pin_get_dt(&key->pin) > 0;

		if (down == key->down) {
			key->same = 0;
			continue;
		}
		if (++key->same < SETTLED) {
			continue;
		}
		key->same = 0;
		key->down = down;
		printk("[%lld] %s %s\n", k_uptime_get(), key->name, down ? "down" : "up");
		if (down) {
			sending = key;
			key_press(key->report, key->usage, UNTIL_RELEASED);
		} else if (sending == key) {
			sending = NULL;
			key_release();
		}
	}
	k_work_reschedule(&scan_work, K_MSEC(SCAN_MS));
}

static void inputs_init(void)
{
	gpio_pin_configure_dt(&light_status, GPIO_OUTPUT_INACTIVE);
	gpio_pin_configure_dt(&light_debug, GPIO_OUTPUT_INACTIVE);
	ARRAY_FOR_EACH_PTR(remote_keys, key) {
		gpio_pin_configure_dt(&key->pin, GPIO_INPUT);
	}
	k_work_reschedule(&scan_work, K_MSEC(SCAN_MS));
}
#else
/* Buttons 0 to 3: up, down, select, back. Held for as long as the button is. */
static const uint16_t button_usage[] = {0x42, 0x43, 0x41, 0x46};

static void button_changed(uint32_t state, uint32_t changed)
{
	for (int i = 0; i < ARRAY_SIZE(button_usage); i++) {
		if (!(changed & BIT(i))) {
			continue;
		}
		if (state & BIT(i)) {
			key_press(REPORT_CONSUMER, button_usage[i], UNTIL_RELEASED);
		} else {
			key_release();
		}
	}
}

static void inputs_init(void)
{
	dk_leds_init();
	dk_buttons_init(button_changed);
}
#endif

static int cmd_send(const struct shell *sh, enum report report, size_t argc, char **argv)
{
	uint16_t usage = strtoul(argv[1], NULL, 0);
	int hold_ms = argc > 2 ? strtol(argv[2], NULL, 0) : TAP_MS;

	if (hold_ms < 1 || key_press(report, usage, hold_ms)) {
		shell_error(sh, "usage or hold time out of range");
		return -EINVAL;
	}
	return 0;
}

static int cmd_key(const struct shell *sh, size_t argc, char **argv)
{
	return cmd_send(sh, REPORT_KEYBOARD, argc, argv);
}

static int cmd_consumer(const struct shell *sh, size_t argc, char **argv)
{
	return cmd_send(sh, REPORT_CONSUMER, argc, argv);
}

static int cmd_system(const struct shell *sh, size_t argc, char **argv)
{
	return cmd_send(sh, REPORT_SYSTEM, argc, argv);
}

static int cmd_status(const struct shell *sh, size_t argc, char **argv)
{
	shell_print(sh, "link %s, %s, advertising %s, max wait %d ms",
		    link ? "up" : "down", link_secure ? "encrypted" : "not encrypted",
		    advertising ? "on" : "off", max_wait_ms);
	return 0;
}

static int cmd_adv(const struct shell *sh, size_t argc, char **argv)
{
	if (!strcmp(argv[1], "on")) {
		advertising_start();
	} else {
		advertising_stop();
	}
	return 0;
}

static int cmd_disconnect(const struct shell *sh, size_t argc, char **argv)
{
	if (!link) {
		shell_error(sh, "link is already down");
		return -ENOTCONN;
	}
	return bt_conn_disconnect(link, BT_HCI_ERR_REMOTE_USER_TERM_CONN);
}

static int cmd_unpair(const struct shell *sh, size_t argc, char **argv)
{
	int err = bt_unpair(BT_ID_DEFAULT, BT_ADDR_LE_ANY);

	shell_print(sh, err ? "unpair failed: %d" : "all bonds removed", err);
	return err;
}

static int cmd_maxwait(const struct shell *sh, size_t argc, char **argv)
{
	max_wait_ms = strtol(argv[1], NULL, 0);
	shell_print(sh, "a waiting press is dropped after %d ms", max_wait_ms);
	return 0;
}

SHELL_STATIC_SUBCMD_SET_CREATE(hid_cmds,
	SHELL_CMD_ARG(key, NULL, "<usage> [hold-ms]  keyboard page", cmd_key, 2, 1),
	SHELL_CMD_ARG(consumer, NULL, "<usage> [hold-ms]  consumer page", cmd_consumer, 2, 1),
	SHELL_CMD_ARG(system, NULL, "<0x81..0x83> [hold-ms]  system control", cmd_system, 2, 1),
	SHELL_CMD(status, NULL, "link state", cmd_status),
	SHELL_CMD_ARG(adv, NULL, "on|off", cmd_adv, 2, 0),
	SHELL_CMD(disconnect, NULL, "drop the link, as the remote does when idle", cmd_disconnect),
	SHELL_CMD(unpair, NULL, "remove all bonds", cmd_unpair),
	SHELL_CMD_ARG(maxwait, NULL, "<ms>  how long a press waits for the link", cmd_maxwait, 2, 0),
	SHELL_SUBCMD_SET_END);
SHELL_CMD_REGISTER(hid, &hid_cmds, "Send keys to the Apple TV", NULL);

int main(void)
{
	int err;
	bool blink = false;

	printk("Antuna Remote bench firmware, %s\n", ON_REMOTE ? "rev A board" : "dev kit");

	inputs_init();

	err = hid_init();
	if (err) {
		printk("HID service failed to start: %d\n", err);
		return 0;
	}
	bt_conn_auth_info_cb_register(&auth_info_callbacks);

	err = bt_enable(NULL);
	if (err) {
		printk("Bluetooth failed to start: %d\n", err);
		return 0;
	}
	settings_load();
	bt_bas_set_battery_level(100);

	advertising_start();

	for (;;) {
		blink = !blink;
		led_advertising(advertising && blink);
		k_sleep(K_MSEC(500));
	}
}
