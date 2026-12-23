switchImage = file.loadImage("images/SWITCH_on_off.png")
switchOnImage = switchImage.getImage(0,128,128,128)
switchOffImage = switchImage.getImage(0,0,128,128)
ledImage = file.loadImage("images/led_red.png")
ledOffImage = ledImage.getImage(0,23,23,23)
ledOnImage = ledImage.getImage(0,0,23,23)


toggleOnSound = file.loadSound("sfx/switchOn.wav")
toggleOffSound = file.loadSound("sfx/switchOff.wav")

ledSprite = new Sprite
ledSprite.image = ledOffImage
ledSprite.x = 494
ledSprite.y = 340
display(4).sprites.push ledSprite

switchSprite = new Sprite
switchSprite.image = switchOffImage
switchSprite.scale = [0.5,0.5]
switchSprite.x = 480
switchSprite.y = 320
switchSprite.localBounds = new Bounds
switchSprite.localBounds.width = switchSprite.image.width
switchSprite.localBounds.height = switchSprite.image.height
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
                ledSprite.image = ledOffImage
                toggleOn = false
            else
                toggleOnSound.play
                switchSprite.image = switchOnImage
                ledSprite.image = ledOnImage
                toggleOn = true
            end if
        end if
    end if
    wasDown = isDown
end while