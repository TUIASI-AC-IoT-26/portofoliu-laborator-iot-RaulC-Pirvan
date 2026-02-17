#include <stdio.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/gpio.h"

#define GPIO_OUTPUT_IO 4
#define GPIO_OUTPUT_PIN_SEL (1ULL << GPIO_OUTPUT_IO)

#define GPIO_INPUT_IO 2
#define GPIO_INPUT_PIN_SEL (1ULL << GPIO_INPUT_IO)

void vButtonTask(void *pvParameters)
{
    while (1)
    {
        if (!gpio_get_level(GPIO_INPUT_IO))
        {
            vTaskDelay(50 / portTICK_PERIOD_MS);
            printf("Button pressed...\n");
        }
    }
}

void app_main(void)
{
    gpio_config_t io_conf = {};
    io_conf.intr_type = GPIO_INTR_DISABLE;
    io_conf.mode = GPIO_MODE_OUTPUT;
    io_conf.pin_bit_mask = GPIO_OUTPUT_PIN_SEL;
    io_conf.pull_down_en = 0;
    io_conf.pull_up_en = 0;
    gpio_config(&io_conf);

    io_conf.mode = GPIO_MODE_INPUT;
    io_conf.pin_bit_mask = GPIO_INPUT_PIN_SEL;
    io_conf.pull_up_en = 1;
    gpio_config(&io_conf);

    xTaskCreate(vButtonTask, "BT", 1024, NULL, tskIDLE_PRIORITY, NULL);

    int counter = 0;
    while (1)
    {
        printf("counter: %d\n", counter++);
        if (counter % 4 == 0)
        {
            printf("Turning the LED on for 1s...\t\t");
            vTaskDelay(1000 / portTICK_PERIOD_MS);
            gpio_set_level(GPIO_OUTPUT_IO, 0);
        }
        else if (counter % 4 == 1)
        {
            printf("Turning the LED off for 500ms...\t");
            vTaskDelay(500 / portTICK_PERIOD_MS);
            gpio_set_level(GPIO_OUTPUT_IO, 1);
        }
        else if (counter % 4 == 2)
        {
            printf("Turning the LED on for 250ms...\t\t");
            vTaskDelay(250 / portTICK_PERIOD_MS);
            gpio_set_level(GPIO_OUTPUT_IO, 0);
        }
        else if (counter % 4 == 3)
        {
            printf("Turning the LED off for 750ms...\t");
            vTaskDelay(750 / portTICK_PERIOD_MS);
            gpio_set_level(GPIO_OUTPUT_IO, 1);
        }


    }
}
