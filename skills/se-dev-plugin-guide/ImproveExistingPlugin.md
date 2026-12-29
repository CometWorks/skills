# Improve an existing plugin with a coding agent

You want a plugin to do something it doesn't do yet, such as support new hardware: another head tracking
protocol, a different controller or a new display. Extending the existing plugin is usually less work than
writing a new one, because it already hooks into the game in the right places. A coding agent can do most
of the coding, and you can use the result in your own game before the plugin's author has seen it.
The same steps are on the web at https://cometworks.github.io/improve-plugin/.

1. Pick a frontier model and a coding agent, such as Claude Code.
2. Ask the agent to research the new hardware and write its protocol down in a document in the repository.
   The tests in step 7 are built from it.
3. Fork the plugin's repository on GitHub and clone your fork. The fork lets you open a pull request later.
   The hub manifest names the plugin's repository, for example the plugin's XML file in the `Plugins`
   folder of [Pulsar Hub](https://github.com/CometWorks/se1-pulsar-hub).
4. Install the development skills into the agent: `npx skills add CometWorks/skills`. See
   [CometWorks/skills](https://github.com/CometWorks/skills) for other agents and a manual install.
5. Prepare the `se-dev-game-code` skill by running `prepare.sh` (Linux) or `Prepare.bat` (Windows) in its
   folder. It decompiles the game and indexes the code, which takes 5 to 15 minutes. If you skip this, the
   agent does it on first use and you wait then.
6. Load your fork into Pulsar as a development folder ([LocalTesting.md](LocalTesting.md)): start Pulsar
   with `-sources`, click **Sources**, then **Add Development Folder**, and pick the clone. The fork has the
   same `Id` as the hub version, so Pulsar loads the fork in its place while the development folder is
   added. Check that the unchanged fork works like the hub version before you change anything.
7. Ask the agent to add the feature. For new hardware, for example: "Add support for <hardware> to this
   plugin. Make the hardware selectable in the plugin's settings and keep the original hardware as the
   default. Don't break the original code path. Build a test suite from the protocol document."
8. Test it yourself in the game, with the new hardware and with the original one. The agent can't see the
   game. Switch the development folder to Release for the final test, since that is the build players get.
   If something fails, give the agent Pulsar's `info.log` and the game log.
9. Commit, push to your fork and open a pull request on the plugin's original repository. Describe what you
   added and how you tested it. Once the author merges it, they release it through the hub as usual.

Your fork works from the development folder the whole time, so you can use the new feature before the
author merges or releases it.

Other players can try your fork before then too. In Pulsar's **Sources** dialog they click
**Add Remote Plugin** and enter your GitHub user name, the repository name, the branch and the manifest XML
file. Pulsar builds the plugin from the latest commit of that branch, checks it for new commits every two
hours, and loads it in place of the hub version, just like your development folder. Ask them only once you
have pushed a version that works for you.

If the author doesn't answer and you want to publish the fork as a plugin of its own, check the original's
license first, then follow [Submitting.md](Submitting.md) with a new `Id` and name, and say in the hub pull
request which plugin it is based on.
