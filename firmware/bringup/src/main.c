/*
 * SPDX-License-Identifier: MIT
 *
 * Bring-up program for the Antuna Remote rev A board.
 *
 * - The debug light D3 blinks once a second: the chip runs.
 * - The status light D2 is on while any key is held.
 * - Each key press and release is logged by name.
 * - The radio advertises as "Antuna rev A". Nothing can connect.
 */

#include <zephyr/bluetooth/bluetooth.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/drivers/hwinfo.h>
#include <zephyr/kernel.h>
#include <zephyr/logging/log.h>

LOG_MODULE_REGISTER(bringup, LOG_LEVEL_INF);

#define KEYS_NODE DT_NODELABEL(keys)
#define POLL_MS 10
#define BEAT_MS 1000
#define BEAT_ON_MS 100

struct key {
	struct gpio_dt_spec pin;
	const char *name;
	bool down;
};

#define KEY(node) { .pin = GPIO_DT_SPEC_GET(node, gpios), .name = DT_PROP(node, label) },

static struct key keys[] = { DT_FOREACH_CHILD(KEYS_NODE, KEY) };

static const struct gpio_dt_spec status = GPIO_DT_SPEC_GET(DT_ALIAS(led_status), gpios);
static const struct gpio_dt_spec debug = GPIO_DT_SPEC_GET(DT_ALIAS(led_debug), gpios);

static const struct bt_data ad[] = {
	BT_DATA_BYTES(BT_DATA_FLAGS, BT_LE_AD_NO_BREDR | BT_LE_AD_GENERAL),
	BT_DATA(BT_DATA_NAME_COMPLETE, CONFIG_BT_DEVICE_NAME, sizeof(CONFIG_BT_DEVICE_NAME) - 1),
};

static void log_reset_cause(void)
{
	uint32_t cause = 0;

	if (hwinfo_get_reset_cause(&cause) == 0) {
		LOG_INF("reset cause 0x%08x", cause);
		hwinfo_clear_reset_cause();
	}
}

static void start_radio(void)
{
	int err = bt_enable(NULL);

	if (err) {
		LOG_ERR("radio did not start: %d", err);
		return;
	}
	err = bt_le_adv_start(BT_LE_ADV_NCONN, ad, ARRAY_SIZE(ad), NULL, 0);
	if (err) {
		LOG_ERR("advertising did not start: %d", err);
		return;
	}
	LOG_INF("advertising as \"%s\"", CONFIG_BT_DEVICE_NAME);
}

int main(void)
{
	int held = 0;

	gpio_pin_configure_dt(&status, GPIO_OUTPUT_INACTIVE);
	gpio_pin_configure_dt(&debug, GPIO_OUTPUT_ACTIVE);

	LOG_INF("Antuna Remote rev A bring-up, %d keys, 32 kHz from %s", (int)ARRAY_SIZE(keys),
		IS_ENABLED(CONFIG_CLOCK_CONTROL_NRF_K32SRC_XTAL) ? "the crystal Y1" : "the chip");
	log_reset_cause();

	ARRAY_FOR_EACH_PTR(keys, key) {
		gpio_pin_configure_dt(&key->pin, GPIO_INPUT);
		/* A key that reads held at power-up is stuck or shorted. */
		if (gpio_pin_get_dt(&key->pin) > 0) {
			LOG_WRN("%s reads held at start", key->name);
		}
	}

	start_radio();

	for (int64_t tick = 0;; tick++) {
		ARRAY_FOR_EACH_PTR(keys, key) {
			bool down = gpio_pin_get_dt(&key->pin) > 0;

			if (down != key->down) {
				key->down = down;
				held += down ? 1 : -1;
				LOG_INF("%s %s (%d held)", key->name, down ? "down" : "up", held);
			}
		}
		gpio_pin_set_dt(&status, held > 0);
		gpio_pin_set_dt(&debug, (tick * POLL_MS) % BEAT_MS < BEAT_ON_MS);
		k_msleep(POLL_MS);
	}
	return 0;
}
