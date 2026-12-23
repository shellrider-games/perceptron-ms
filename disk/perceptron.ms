switchImage = file.loadImage("images/SWITCH_on_off.png")
switchOnImage = switchImage.getImage(0,128,128,128)
switchOffImage = switchImage.getImage(0,0,128,128)

toggleOnSound = file.loadSound("sfx/switchOn.wav")
toggleOffSound = file.loadSound("sfx/switchOff.wav")

switchSprite = new Sprite
switchSprite.image = switchOffImage
switchSprite.x = 480
switchSprite.y = 320
switchSprite.localBounds = new Bounds
switchSprite.localBounds.width = 128
switchSprite.localBounds.height = 128
display(4).sprites.push switchSprite

wasDown = false
toggleOn = false
while true
    isDown = mouse.button
    if isDown and not wasDown then
        if switchSprite.contains(mouse) then
            if toggleOn then
                toggleOffSound.play
                switchSprite.image = switchOffImage
                toggleOn = false
            else
                toggleOnSound.play
                switchSprite.image = switchOnImage
                toggleOn = true
            end if
        end if
    end if
    wasDown = isDown
end while