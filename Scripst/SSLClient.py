#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Sep 21 19:13:14 2021

@author: christer
"""

import socket
import ssl

host_addr = '127.0.0.1' # Local host
host_port = 8101
server_sni_hostname = 'localhost'
server_cert = 'server.crt'
# Part 2: client2.crt is signed by server.crt (acting as CA).
# For Part 1 use 'client.crt' / 'client.key'.
client_cert = 'client2.crt'
client_key = 'client2.key'

context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH, cafile=server_cert)
context.load_cert_chain(certfile=client_cert, keyfile=client_key)

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
conn = context.wrap_socket(s, server_side=False, server_hostname=server_sni_hostname)
conn.connect((host_addr, host_port))
print("SSL established. Peer: {}".format(conn.getpeercert()))
conn.send(b"Students in Applied Computer Security trying out certificates")
input('Now, go and check if the server got our message, did it work (Y/N)?')
conn.close()
