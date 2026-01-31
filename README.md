# Sparks Puzzle Game

This puzzle game is based on a magic system used by þeremin in [their
glowfic](https://glowfic.com/posts/48517). It requires pygame to run.

You have a certain number of "slots", each of which can hold a "spark". Sparks
have numerical "levels". Left-click on an empty slot to make a spark of level 1.
By clicking and dragging, you can merge together two sparks of the same level;
two sparks of level 1 make a level 2, two of level 2 make a level 3, and so
forth. You can also merge more than two sparks of the same level, by dragging a
spark over two or more others.

You can split a spark back into its component pieces by right-clicking it.
Right-clicking a spark of level 1 (or the "base level", see later) will delete
it. A spark "remembers" what sparks, and how many sparks, it was made of; to see
what those components are see the right side of the screen.

Making a level-4 spark with four slots is pretty easy. But can you make a
level-5 in four slots? How high can you get in five slots?

The "base level" and "slots needed" settings control what kind of spark appears
when you left-click on an empty slot. For example, if you already know how to
make a level-5 spark in four slots, you can set the base level to 5 and the
slots needed to 4; then, when you click an empty slot, a level-5 spark will be
created, but only if you have 4 free slots. This is useful, for example, when
you're trying to make a big spark in five slots out of level-5 sparks, and you
don't want to repeatedly go through the process of making each new level-5.
