// A client that never opens the terminal must not reserve the port forever.
import * as fs from 'fs';
import { connect } from 'ubus';

const name = 'dockerman-ttyd';
const key = ARGV[0];
const marker = ARGV[1];

sleep(60000);
const lock = fs.open('/var/run/dockerman-console.lock', 'a');
if (!lock || !lock.lock('x') || !fs.unlink(marker))
	exit(0);

// The instance may already have exited and its port may have been reused.
// Only delete the launch whose command still contains our unique marker.
const bus = connect();
const services = bus.call('service', 'list', { name: name, verbose: true });
const instance = services?.[name]?.instances?.[key];
if (instance && index(instance.command, marker) >= 0)
	bus.call('service', 'delete', { name: name, instance: key });
