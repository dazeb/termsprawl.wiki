<｜｜DSML｜｜ calls>
<｜｜DSML｜｜ invoke name="bash">
<｜｜DSML｜｜ parameter name="command" string="true">ls -la && ls -R src/renderer/src/state 2>/dev/null | head -50</｜｜DSML｜｜ parameter>
</｜｜DSML｜｜ invoke>
<｜｜DSML｜｜ invoke name="bash">
<｜｜DSML｜｜ parameter name="command" string="true">find . -path ./node_modules -prune -o -name "*.ts" -print 2>/dev/null | grep -i -E "state|canvas|tab|history|project" | head -60</｜｜DSML｜｜ parameter>
</｜｜DSML｜｜ invoke>
</｜｜DSML｜｜ calls>

Sources: [src/renderer/src/state/workspace.ts](https://github.com/dazeb/termsprawl/blob/0d4393be54c6200beedd91bb636e5296c30472c5/src/renderer/src/state/workspace.ts#L1) [src/renderer/src/state/projects.ts](https://github.com/dazeb/termsprawl/blob/0d4393be54c6200beedd91bb636e5296c30472c5/src/renderer/src/state/projects.ts#L1) [src/renderer/src/state/history.ts](https://github.com/dazeb/termsprawl/blob/0d4393be54c6200beedd91bb636e5296c30472c5/src/renderer/src/state/history.ts#L1) [src/renderer/src/components/TabBar.tsx](https://github.com/dazeb/termsprawl/blob/0d4393be54c6200beedd91bb636e5296c30472c5/src/renderer/src/components/TabBar.tsx#L1)
