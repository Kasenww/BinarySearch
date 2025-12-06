---
title: BinarySearch
emoji: 😻
colorFrom: indigo
colorTo: gray
sdk: gradio
sdk_version: 6.0.2
app_file: app.py
pinned: false
short_description: Visualize Binary Search
---

# Algorithm Name
    Binary Search

##  Demo video/gif/screenshot of test
    <img src="test_output_1.png" alt="test output 1" width="400">
    <img src="test_output_2.png" alt="test output 1" width="400">

## Problem Breakdown & Computational Thinking
    Decomposition:
    - compute mid=list[(lower+higher)/2]
    - compare mid with target
    - if mid == target then return mid; if mid < target then set lower = mid + 1; if mid > target then set higher = mid - 1
    - repeat until lower > higher

    Pattern Recognition:
    Repeated loop pattern: pick middle -> compare -> half the range. The active interval shrinks each iteration and halfs the range

    Abstraction:
    Details shown to user:
    - Sorted array as bars/boxes with values
    - lower, mid, higher ground markers colored
    - The region that are used to search highlighted, discarded regions dimmed
    - Comparison outcome each step
    - Final return value: index of target or not found

    Details hide from user:
    - Arithmetic for mid and bounds computing details
    - Internal event queue and rendering mechanics

    Algorithm Design:
        Input:
            User chooses array size n and value range, then give a randomized list or enter a custom list
            User inputs a target
        
        Processing:
            Generate an event stream with a Python generator
            Maintain runtime state in a Gradio State object
            Each button press advances the generator by one step or repeatedly, updates state

        Output:
            Shriking the range on each press of "next step" by user
            Live counters and highlights
            Final return: found or not found with iteration counts
## Hugging Face Link
    Hugging Face Link: https://huggingface.co/spaces/Maple123321/BinarySearch

## Author & Acknowledgment
    Author: Wenze Gu
    Acknowledgment: GPT-5 was used for grammar polishing, summarization, and preliminary code suggestions. Substantive technical decisions and the final implementation were performed by the author. 