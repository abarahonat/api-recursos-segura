# ZAP Scanning Report

ZAP by [Checkmarx](https://checkmarx.com/).


## Summary of Alerts

| Risk Level | Number of Alerts |
| --- | --- |
| High | 0 |
| Medium | 0 |
| Low | 0 |
| Informational | 1 |




## Insights

| Level | Reason | Site | Description | Statistic |
| --- | --- | --- | --- | --- |
| Info | Informational | http://api:8000 | Percentage of responses with status code 2xx | 31 % |
| Info | Informational | http://api:8000 | Percentage of responses with status code 4xx | 68 % |
| Info | Informational | http://api:8000 | Percentage of endpoints with content type application/json | 100 % |
| Info | Informational | http://api:8000 | Percentage of endpoints with method GET | 55 % |
| Info | Informational | http://api:8000 | Percentage of endpoints with method POST | 44 % |
| Info | Informational | http://api:8000 | Count of total endpoints | 27    |







## Alerts

| Name | Risk Level | Number of Instances |
| --- | --- | --- |
| A Client Error response code was returned by the server | Informational | 26 |




## Alert Detail



### [ A Client Error response code was returned by the server ](https://www.zaproxy.org/docs/alerts/100000/)



##### Informational (High)

### Description

A response code of 422 was returned by the server.
This may indicate that the application is failing to handle unexpected input correctly.
Raised by the 'Alert on HTTP Response Code Error' script

* URL: http://api:8000
  * Node Name: `http://api:8000`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://api:8000/
  * Node Name: `http://api:8000/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://api:8000/265612141149775299
  * Node Name: `http://api:8000/265612141149775299`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://api:8000/auth
  * Node Name: `http://api:8000/auth`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://api:8000/auth/
  * Node Name: `http://api:8000/auth/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://api:8000/auth/1561893487156174062
  * Node Name: `http://api:8000/auth/1561893487156174062`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://api:8000/auth/actuator/health
  * Node Name: `http://api:8000/auth/actuator/health`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://api:8000/recursos/10
  * Node Name: `http://api:8000/recursos/10`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://api:8000/recursos/10/2451711603724486426
  * Node Name: `http://api:8000/recursos/10/2451711603724486426`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://api:8000/recursos/44259175222180668
  * Node Name: `http://api:8000/recursos/44259175222180668`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://api:8000/recursos/buscar
  * Node Name: `http://api:8000/recursos/buscar`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://api:8000/recursos/buscar%3Fq=%2522%253Bprint%2528chr%2528122%2529.chr%252897%2529.chr%2528112%2529.chr%252895%2529.chr%2528116%2529.chr%2528111%2529.chr%2528107%2529.chr%2528101%2529.chr%2528110%2529%2529%253B%2524var%253D%2522
  * Node Name: `http://api:8000/recursos/buscar (q)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://api:8000/recursos/buscar/
  * Node Name: `http://api:8000/recursos/buscar/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
