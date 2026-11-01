# Private Bev 36C review viewer

Isolated preview deployment on a private branch. A random high-entropy URL path must be supplied through the `BEV_VIEWER_TOKEN` Railway environment variable. The server returns 404 for all other paths and does not log access paths. Original private asset and approved character remain untouched. Delete this preview service when review is complete.
