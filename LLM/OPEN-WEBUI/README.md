# Open WebUI

Used Ansible Playbook to install and spin up Open WebUI using Docker. Once that was set, used local computer to connect through browser and created admin account.

Interestingly, even though the API call I made through CLI was fine, using the chat interface of Open WebUI failed due to the context window `4096` being too small. This is becuase Open WebUI attaches all the tools with every request which causes over 10K of context window.

By removing all the builtin tools, the model was able to respond to my 'hi'.