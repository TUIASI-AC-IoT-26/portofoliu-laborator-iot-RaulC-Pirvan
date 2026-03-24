#include <string.h>
#include <sys/param.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_mac.h"
#include "esp_wifi.h"
#include "esp_event.h"
#include "esp_log.h"
#include "nvs_flash.h"

#include "lwip/err.h"
#include "lwip/sys.h"
#include "freertos/event_groups.h"

#include "esp_http_server.h"

void wifi_init_sta(void); // forward declaration ca să știe compilatorul că există funcția

/* Our URI handler function to be called during GET /uri request */
esp_err_t get_handler(httpd_req_t *req)
{
    wifi_init_sta(); // asigură STA mode

    // Scan config
    wifi_scan_config_t scan_config = {
        .ssid = 0,
        .bssid = 0,
        .channel = 0,
        .show_hidden = false
    };

    ESP_ERROR_CHECK(esp_wifi_scan_start(&scan_config, true)); // blocking

    uint16_t number = 20;
    wifi_ap_record_t ap_info[20];
    ESP_ERROR_CHECK(esp_wifi_scan_get_ap_records(&number, ap_info));

    char html[4096]; // mare buffer ca să nu overflow
    strcpy(html, "<html><body>");
    strcat(html, "<form action=\"/results.html\" method=\"post\">");
    strcat(html, "<label>Networks found:</label><br>");
    strcat(html, "<select name=\"ssid\">");

    for (int i = 0; i < number; i++) {
        if (strlen((char*)ap_info[i].ssid) == 0) continue; // skip empty SSID

        char line[128];
        snprintf(line, sizeof(line),
                 "<option value=\"%s\">%s (%d dBm)</option>",
                 ap_info[i].ssid,
                 ap_info[i].ssid,
                 ap_info[i].rssi);
        strcat(html, line);
    }

    strcat(html, "</select><br>");
    strcat(html, "<label>Password:</label><br>");
    strcat(html, "<input type=\"password\" name=\"ipass\"><br>");
    strcat(html, "<input type=\"submit\" value=\"Submit\">");
    strcat(html, "</form></body></html>");

    httpd_resp_send(req, html, HTTPD_RESP_USE_STRLEN);
    return ESP_OK;
}

/* Our URI handler function to be called during POST /uri request */
esp_err_t post_handler(httpd_req_t *req)
{
    char content[100] = {0};

    size_t recv_size = MIN(req->content_len, sizeof(content));

    int ret = httpd_req_recv(req, content, recv_size);
    if (ret <= 0) {
        if (ret == HTTPD_SOCK_ERR_TIMEOUT) {
            httpd_resp_send_408(req);
        }
        return ESP_FAIL;
    }

    content[ret] = '\0';

    char ssid[32], pass[64];
    sscanf(content, "ssid=%[^&]&ipass=%s", ssid, pass);

    ESP_LOGI("POST", "SSID: %s", ssid);
    ESP_LOGI("POST", "PASS: %s", pass);

    nvs_handle_t nvs;
    nvs_open("storage", NVS_READWRITE, &nvs);

    nvs_set_str(nvs, "ssid", ssid);
    nvs_set_str(nvs, "pass", pass);

    nvs_commit(nvs);
    nvs_close(nvs);

    char response[200];
    sprintf(response,
        "<html><body>"
        "<h1>Saved!</h1>"
        "<p>SSID: %s</p>"
        "<p>Password: %s</p>"
        "</body></html>",
        ssid, pass);

    httpd_resp_send(req, response, HTTPD_RESP_USE_STRLEN);

    return ESP_OK;
}

/* URI handler structure for GET /uri */
httpd_uri_t uri_get = {
    .uri      = "/",
    .method   = HTTP_GET,
    .handler  = get_handler,
    .user_ctx = NULL
};

/* URI handler structure for POST /uri */
httpd_uri_t uri_post = {
    .uri      = "/results.html",
    .method   = HTTP_POST,
    .handler  = post_handler,
    .user_ctx = NULL
};

/* Function for starting the webserver */
httpd_handle_t start_webserver(void)
{
    /* Generate default configuration */
    httpd_config_t config = HTTPD_DEFAULT_CONFIG();

    /* Empty handle to esp_http_server */
    httpd_handle_t server = NULL;

    /* Start the httpd server */
    if (httpd_start(&server, &config) == ESP_OK) {
        /* Register URI handlers */
        httpd_register_uri_handler(server, &uri_get);
        httpd_register_uri_handler(server, &uri_post);
    }
    /* If server failed to start, handle will be NULL */
    return server;
}

/* Function for stopping the webserver */
void stop_webserver(httpd_handle_t server)
{
    if (server) {
        /* Stop the httpd server */
        httpd_stop(server);
    }
}