Apply `tox --force-dep` to the dependencies of the package under test, as tox does with pip. They were installed as the
package declares them, so a forced version outside that range was replaced.
