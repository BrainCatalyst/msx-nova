set throttle off
after time 4 {
    screenshot /Users/tk/Desktop/84_MSXdev3/docs/screenshots/steamhound_title.png
    keymatrixdown 8 1
    after time 0.1 {
        keymatrixup 8 1
        after time 3.5 {
            screenshot /Users/tk/Desktop/84_MSXdev3/docs/screenshots/steamhound_stage01.png
            keymatrixdown 7 2
            after time 0.1 {
                keymatrixup 7 2
                after time 0.4 {
                    keymatrixdown 8 4
                    after time 0.1 {
                        keymatrixup 8 4
                        after time 0.3 {
                            keymatrixdown 8 1
                            after time 0.1 {
                                keymatrixup 8 1
                                after time 3.5 {
                                    screenshot /Users/tk/Desktop/84_MSXdev3/docs/screenshots/steamhound_stage16.png
                                    exit
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
