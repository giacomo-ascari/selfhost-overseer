import asyncio
import logging
from os import getenv
import sys
import requests
import json
import aiohttp

# api.porkbun.com
# https://docs.docker.com/compose/gettingstarted/

API_KEY = getenv("PORKBUN_KEY")
SECRET_API_KEY = getenv("PORKBUN_SECRET_KEY")
DOMAIN = getenv("DOMAIN")

async def main():
    
    old_ip = None

    while True:

        if old_ip == None:
            logging.info(f"Starting up...")
        else:
            logging.info(f"Waiting for 60 seconds before next check...")
            await asyncio.sleep(60)

        try:

            async with aiohttp.ClientSession() as session:

                logging.info(f"Pinging Porkbun API...")

                data = { "apikey": f"{API_KEY }", "secretapikey": f"{SECRET_API_KEY}" }
                async with session.post('https://api.porkbun.com/api/json/v3/ping', data=json.dumps(data)) as response:
                    text = await response.text()
                    if response.status != 200:
                        logging.error(f"Porkbun API responded with error {response.status}: {text}")
                        #await queue_out.put(f"Could't ping Porkbun API: {response.status} - {text}")
                        continue

                curr_ip = json.loads(text)["yourIp"]
                logging.info(f"Current IP is {curr_ip}")

                if not old_ip == None and old_ip == curr_ip:
                    logging.info(f"IP is already up-to-date")
                    continue
                
                old_ip = curr_ip

                logging.info(f"Retrieving DNS entry ID...")
                data = { "apikey": f"{API_KEY }", "secretapikey": f"{SECRET_API_KEY}" }

                async with session.post(f'https://api.porkbun.com/api/json/v3/dns/retrieve/{DOMAIN}', data=json.dumps(data)) as response:
                    text = await response.text()
                    if response.status != 200:
                        logging.error(f"Porkbun API responded with error {response.status}: {text}")
                        continue
                dns_id = json.loads(text)["records"][0]["id"]

                logging.info(f"Updating DNS entry...")
                data = { "apikey": f"{API_KEY }", "secretapikey": f"{SECRET_API_KEY}", "name": "", "type": "A", "content": curr_ip }
                
                async with session.post(f'https://api.porkbun.com/api/json/v3/dns/edit/{DOMAIN}/{dns_id}', data=json.dumps(data)) as response:
                    text = await response.text()
                    if response.status != 200:
                        logging.error(f"Porkbun API responded with error {response.status}: {text}")
                        #await queue_out.put(f"Could't update DNS entry through Porkbun API: {response.status} - {text}")
                        continue
                
                logging.info(f"Updated ({text})")

        except Exception as e:

            logging.error(e)       



if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stdout,
        format='%(asctime)s %(levelname)-8s %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S')
    asyncio.run(main())