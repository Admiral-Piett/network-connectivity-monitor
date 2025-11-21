# network-connectivity-monitor
This is an app that will monitor network latency over time.

## Steps to Use
1. Set `OUTPUT_DIRECTORY` - which is where your output files will be located.
2. `cd src`
3. `python app.py`

Then you can click on the `.html` file in your `OUTPUT_DIRECTORY`, open it in a browser, then (optionally) add 
the Chrome extension to auto-refresh the page and review the ongoing line-graph.  Refreshing the page will 
update the data.

It will also roll over to a new file on the next day.
